"""FastAPI application: lifespan, routes, error handlers, security headers."""

from __future__ import annotations

import datetime as dt
import threading
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from http import HTTPStatus
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict

from seance_publique.agent import ErreurAgent, Trace
from seance_publique.corpus import Couverture, Statut, institution
from seance_publique.demarrage import Services
from seance_publique.reponses import MESSAGES_ERREUR, CodeErreur, ReponseAPI

# Swagger UI copied from swagger-ui-dist (docs/LISEZMOI.md), served without a CDN.
DOSSIER_DOCS = Path(__file__).parent / "docs"
# The citizen's interface: HTML, CSS and JS without a build step (E8).
DOSSIER_STATIC = Path(__file__).parent / "static"

CODES_HTTP: dict[CodeErreur, HTTPStatus] = {
    "question_vide": HTTPStatus.UNPROCESSABLE_CONTENT,
    "question_trop_longue": HTTPStatus.UNPROCESSABLE_CONTENT,
    "commune_inconnue": HTTPStatus.UNPROCESSABLE_CONTENT,
    "requete_invalide": HTTPStatus.UNPROCESSABLE_CONTENT,
    "point_inconnu": HTTPStatus.NOT_FOUND,
    "llm_indisponible": HTTPStatus.BAD_GATEWAY,
    "sortie_invalide": HTTPStatus.BAD_GATEWAY,
    "plafond_atteint": HTTPStatus.SERVICE_UNAVAILABLE,
    "configuration_invalide": HTTPStatus.SERVICE_UNAVAILABLE,
    "erreur_interne": HTTPStatus.INTERNAL_SERVER_ERROR,
}

# Every resource from our own origin only: no inline script or style, no CDN.
# Applied to every response, JSON included.
EN_TETES_SECURITE = {
    "Content-Security-Policy": "default-src 'self'",
    "X-Content-Type-Options": "nosniff",
}


# --- Request and response bodies ---


class RequeteQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str
    commune: str | None = None  # slug; checked by the agent against the register


class ReponseQuestion(BaseModel):
    reponse: ReponseAPI
    coulisses: Trace


class DetailErreur(BaseModel):
    code: CodeErreur
    message: str


class CorpsErreur(BaseModel):
    erreur: DetailErreur
    coulisses: Trace | None = None  # what the agent did before failing


class PointComplet(BaseModel):
    """A whole point, for Vérifier: the citation's `paragraphe` indexes `paragraphes`."""

    point_id: str
    institution: str
    commune: str
    seance_id: str
    date: dt.date
    statut: Statut
    numero: int
    intitule: str
    matiere: str | None
    paragraphes: list[str]
    url: str
    url_seance: str


def _erreur(code: CodeErreur, coulisses: Trace | None = None) -> JSONResponse:
    corps = CorpsErreur(
        erreur=DetailErreur(code=code, message=MESSAGES_ERREUR[code]), coulisses=coulisses
    )
    return JSONResponse(
        corps.model_dump(mode="json", exclude_none=True),
        status_code=CODES_HTTP[code],
        headers=EN_TETES_SECURITE,
    )


def creer_app(charger: Callable[[], Services]) -> FastAPI:
    """Build the application; `charger` runs once, at startup (lifespan).

    Args:
        charger: loads the services (`construire_services` with the settings,
            or a fake agent and fictitious points in the tests).

    Returns:
        The FastAPI application, for uvicorn or `TestClient`.
    """
    # One question at a time: the cost log keeps its total in memory and the
    # search shares one embedding model (single local user, §10).
    verrou = threading.Lock()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.services = charger()
        yield

    # FastAPI's own /docs and /redoc load their script from a CDN and start it
    # with an inline script: both forbidden by the CSP. Our /docs (mounted at
    # the end) serves Swagger UI from the package, started by a separate file.
    app = FastAPI(title="Séance publique", lifespan=lifespan, docs_url=None, redoc_url=None)

    def services(request: Request) -> Services:
        resultat: Services = request.app.state.services
        return resultat

    @app.middleware("http")
    async def en_tetes_securite(
        request: Request, suivant: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        reponse = await suivant(request)
        reponse.headers.update(EN_TETES_SECURITE)
        return reponse

    @app.exception_handler(RequestValidationError)
    async def requete_invalide(request: Request, exc: RequestValidationError) -> JSONResponse:
        return _erreur("requete_invalide")

    @app.exception_handler(Exception)
    async def erreur_interne(request: Request, exc: Exception) -> JSONResponse:
        # Starlette raises the exception again after this handler: uvicorn
        # writes it with its stack trace to the server log. The citizen sees
        # the generic message only.
        return _erreur("erreur_interne")

    # Plain `def` routes: FastAPI runs them in a worker thread, so the
    # synchronous agent does not block the event loop.

    @app.post(
        "/api/questions",
        response_model=ReponseQuestion,
        responses={
            HTTPStatus.UNPROCESSABLE_CONTENT: {"model": CorpsErreur},
            HTTPStatus.BAD_GATEWAY: {"model": CorpsErreur},
            HTTPStatus.SERVICE_UNAVAILABLE: {"model": CorpsErreur},
        },
    )
    def poser_question(
        requete: RequeteQuestion, request: Request
    ) -> ReponseQuestion | JSONResponse:
        agent = services(request).agent
        with verrou:
            try:
                resultat = agent.repondre(requete.question, commune=requete.commune, origine="api")
            except ErreurAgent as e:  # already in the cost log, with its code
                return _erreur(e.code, e.trace)
        return ReponseQuestion(reponse=resultat.reponse, coulisses=resultat.coulisses)

    @app.get("/api/couverture")
    def couverture(request: Request) -> Couverture:
        return services(request).couverture

    @app.get(
        "/api/points/{point_id:path}",
        response_model=PointComplet,
        responses={HTTPStatus.NOT_FOUND: {"model": CorpsErreur}},
    )
    def point(point_id: str, request: Request) -> PointComplet | JSONResponse:
        corpus = services(request).corpus
        trouve = corpus.points.get(point_id)
        if trouve is None:
            return _erreur("point_inconnu")
        seance = corpus.seance_de(trouve)
        return PointComplet(
            point_id=trouve.id,
            institution=institution(seance.commune),
            commune=seance.commune,
            seance_id=seance.id,
            date=seance.date,
            statut=seance.statut,
            numero=trouve.numero,
            intitule=trouve.intitule,
            matiere=trouve.matiere,
            paragraphes=trouve.paragraphes,
            url=trouve.url,
            url_seance=seance.url,
        )

    # The mount at / below would answer /docs with a 404: redirect explicitly.
    @app.get("/docs", include_in_schema=False)
    def docs() -> RedirectResponse:
        return RedirectResponse("/docs/")

    # Mounted last: routes declared above take precedence. `html=True` serves
    # index.html at /docs/ (/docs redirects there).
    app.mount("/docs", StaticFiles(directory=DOSSIER_DOCS, html=True), name="docs")
    # The interface at /, mounted after everything else: /api and /docs win.
    app.mount("/", StaticFiles(directory=DOSSIER_STATIC, html=True), name="interface")
    return app
