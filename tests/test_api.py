"""JSON API with the fake LLM and fictitious points (no network, no index)."""

from __future__ import annotations

import pytest
from agent_fictif import (
    CORPUS,
    COUVERTURE,
    ECOLE_SUBSIDE,
    QUESTION_SCENARIO,
    fabriquer,
)
from fastapi.testclient import TestClient
from test_agent import scenario_hannut

from seance_publique.agent import ErreurClientLLM
from seance_publique.agent.client import ConfigurationInvalide
from seance_publique.api import CODES_HTTP, creer_app
from seance_publique.demarrage import Services
from seance_publique.reponses import MESSAGES_ERREUR, CodeErreur


def _client(script=(), **kwargs):
    agent, faux, journal, recherche = fabriquer(script, **kwargs)
    chargements = []

    def charger():
        chargements.append(1)
        return Services(agent=agent, corpus=CORPUS, couverture=COUVERTURE, recherche=recherche)

    # raise_server_exceptions=False: see the 500 the citizen gets, not the exception.
    client = TestClient(creer_app(charger), raise_server_exceptions=False)
    return client, faux, journal, chargements


@pytest.fixture
def api():
    client, faux, journal, chargements = _client()
    with client:  # runs the lifespan
        yield client, faux, journal, chargements


def _erreur(reponse, code):
    assert reponse.status_code == CODES_HTTP[code]
    corps = reponse.json()
    assert corps["erreur"] == {"code": code, "message": MESSAGES_ERREUR[code]}
    return corps


# --- Startup and headers ---


def test_every_error_code_has_an_http_status():
    from typing import get_args

    # mypy does not check that a dict covers every value of a Literal.
    assert set(CODES_HTTP) == set(get_args(CodeErreur))


def test_services_are_loaded_once_at_startup(api):
    client, _, _, chargements = api
    client.get("/api/couverture")
    client.get("/api/couverture")
    assert chargements == [1]


def test_every_response_carries_the_csp(api):
    client, _, _, _ = api
    for reponse in (
        client.get("/api/couverture"),
        client.post("/api/questions", json={}),
        client.get("/api/points/inconnu"),
    ):
        assert reponse.headers["content-security-policy"] == "default-src 'self'"
        assert reponse.headers["x-content-type-options"] == "nosniff"


def test_swagger_ui_is_served_locally_without_inline_script(api):
    import re

    client, _, _, _ = api
    page = client.get("/docs/")
    assert page.status_code == 200
    assert page.headers["content-security-policy"] == "default-src 'self'"
    scripts = re.findall(r"<script([^>]*)>(.*?)</script>", page.text, flags=re.DOTALL)
    assert scripts and all(contenu.strip() == "" for _, contenu in scripts)  # no inline code
    sources = re.findall(r'(?:src|href)="([^"]+)"', page.text)
    assert all(source.startswith("/") for source in sources)  # same origin, no CDN
    for source in sources:
        assert client.get(source).status_code == 200
    assert client.get("/docs", follow_redirects=False).status_code in (301, 307)
    assert client.get("/redoc").status_code == 404
    assert "/api/questions" in client.get("/openapi.json").json()["paths"]


def test_interface_is_served_at_the_root_without_inline_script_or_style(api):
    import re

    client, _, _, _ = api
    page = client.get("/")
    assert page.status_code == 200 and "text/html" in page.headers["content-type"]
    assert page.headers["content-security-policy"] == "default-src 'self'"
    scripts = re.findall(r"<script([^>]*)>(.*?)</script>", page.text, flags=re.DOTALL)
    assert scripts and all(contenu.strip() == "" for _, contenu in scripts)
    assert "<style" not in page.text and " style=" not in page.text
    assert not re.search(r"\son[a-z]+=", page.text)  # no inline event handler
    sources = re.findall(r'(?:src|href)="([^"]+)"', page.text)
    assert set(sources) == {"/favicon.svg", "/style.css", "/app.js"}
    for source in sources:
        assert client.get(source).status_code == 200
    # The API still wins over the interface mounted at /.
    assert client.get("/api/couverture").headers["content-type"] == "application/json"


def test_interface_script_never_inserts_html():
    # Every text from the API or the LLM is shown as plain text (§8, injection).
    from seance_publique.api.app import DOSSIER_STATIC

    script = (DOSSIER_STATIC / "app.js").read_text(encoding="utf-8")
    for interdit in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
        assert interdit not in script


# --- POST /api/questions ---


def test_question_without_commune_returns_the_choice_with_200_and_no_llm_call(api):
    client, faux, journal, _ = api
    reponse = client.post("/api/questions", json={"question": QUESTION_SCENARIO})
    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["reponse"]["type"] == "choix_commune"
    assert [c["commune"] for c in corps["reponse"]["communes"]] == ["autreville", "fictiville"]
    assert corps["coulisses"]["etapes"][0]["origine"] == "aucune"
    assert faux.requetes == [] and journal.lignes[0].origine == "api"


def test_scenario_with_the_commune_returns_a_cited_chronology_and_the_coulisses():
    client, _, journal, _ = _client(scenario_hannut())
    with client:
        reponse = client.post(
            "/api/questions", json={"question": QUESTION_SCENARIO, "commune": "fictiville"}
        )
    assert reponse.status_code == 200
    corps = reponse.json()
    chronologie = corps["reponse"]
    assert chronologie["type"] == "chronologie"
    citation = chronologie["entrees"][-1]["citations"][0]
    assert citation["point_id"] == ECOLE_SUBSIDE.id
    assert citation["paragraphe"] == 0 and citation["date"] == "2031-03-03"
    coulisses = corps["coulisses"]
    assert [e["type"] for e in coulisses["etapes"]][:3] == ["commune", "llm", "outil"]
    assert coulisses["etapes"][2]["arguments"] == {"topic": "écoles communales"}
    assert coulisses["cout_usd"] > 0  # computed totals are in the JSON
    assert coulisses["tarifs_releves_le"] == "2031-01-01"  # « indicatif, tarifs relevés le … »
    assert journal.lignes[0].origine == "api" and journal.lignes[0].issue == "chronologie"


def test_unknown_commune_is_a_422_with_the_coulisses(api):
    client, faux, _, _ = api
    reponse = client.post("/api/questions", json={"question": "Les écoles ?", "commune": "nulle"})
    corps = _erreur(reponse, "commune_inconnue")
    assert corps["coulisses"]["erreur"] == "commune_inconnue" and faux.requetes == []


@pytest.mark.parametrize(
    ("question", "code"),
    [("   ", "question_vide"), ("<b></b>", "question_vide"), ("x" * 501, "question_trop_longue")],
)
def test_empty_or_too_long_question_is_a_422(api, question, code):
    client, _, _, _ = api
    _erreur(client.post("/api/questions", json={"question": question}), code)


@pytest.mark.parametrize(
    "corps",
    [{}, {"question": 12}, {"question": "Les écoles ?", "autre": 1}, "pas un objet"],
)
def test_malformed_body_is_a_422_in_our_error_format(api, corps):
    client, _, _, _ = api
    reponse = _erreur(client.post("/api/questions", json=corps), "requete_invalide")
    assert "detail" not in reponse  # FastAPI's own format would leak field names


def _panne(requete):
    raise ErreurClientLLM("503")


def _mauvaise_cle(requete):
    raise ConfigurationInvalide("Invalid bearer token")


@pytest.mark.parametrize(
    ("script", "kwargs", "code", "statut"),
    [
        ([_panne], {}, "llm_indisponible", 502),
        ([_mauvaise_cle], {}, "configuration_invalide", 503),
        ([], {"plafond_usd": 0.0}, "plafond_atteint", 503),
    ],
)
def test_provider_and_cap_errors_map_to_502_and_503(script, kwargs, code, statut):
    client, _, _, _ = _client(script, **kwargs)
    with client:
        reponse = client.post(
            "/api/questions", json={"question": "Les écoles ?", "commune": "fictiville"}
        )
    assert reponse.status_code == statut
    _erreur(reponse, code)
    assert "Invalid bearer token" not in reponse.text  # no technical detail


def test_unexpected_exception_is_a_500_without_technical_detail():
    def bogue(requete):
        raise RuntimeError("secret internal detail")

    client, _, journal, _ = _client([bogue])
    with client:
        reponse = client.post(
            "/api/questions", json={"question": "Les écoles ?", "commune": "fictiville"}
        )
    _erreur(reponse, "erreur_interne")
    assert "secret" not in reponse.text and "RuntimeError" not in reponse.text
    assert reponse.headers["content-security-policy"] == "default-src 'self'"
    assert journal.lignes[0].issue == "erreur_interne"


# --- POST /api/questions/flux (SSE, E9) ---


def _evenements(reponse):
    """(event, data) pairs of an SSE body; keep-alive comments are skipped."""
    import json

    evenements = []
    for bloc in reponse.text.split("\n\n"):
        lignes = [ligne for ligne in bloc.split("\n") if ligne and not ligne.startswith(":")]
        if not lignes:
            continue
        champs = dict(ligne.split(": ", 1) for ligne in lignes)
        evenements.append((champs["event"], json.loads(champs["data"])))
    return evenements


def _flux(client, corps):
    return client.post("/api/questions/flux", json=corps)


def test_stream_sends_each_step_then_the_same_answer_as_the_json_route():
    client, _, journal, _ = _client(scenario_hannut())
    with client:
        reponse = _flux(client, {"question": QUESTION_SCENARIO, "commune": "fictiville"})
    assert reponse.status_code == 200
    assert reponse.headers["content-type"].startswith("text/event-stream")
    assert reponse.headers["content-security-policy"] == "default-src 'self'"
    evenements = _evenements(reponse)
    noms = [nom for nom, _ in evenements]
    assert noms[-1] == "reponse" and set(noms[:-1]) == {"etape"}
    final = evenements[-1][1]
    assert final["reponse"]["type"] == "chronologie"
    # The steps streamed are the steps of the final « coulisses », in order.
    assert [data for _, data in evenements[:-1]] == final["coulisses"]["etapes"]
    assert [data["type"] for _, data in evenements[:3]] == ["commune", "llm", "outil"]
    assert journal.lignes[0].origine == "api" and journal.lignes[0].issue == "chronologie"


def test_stream_without_commune_ends_with_the_choice():
    client, faux, _, _ = _client()
    with client:
        evenements = _evenements(_flux(client, {"question": QUESTION_SCENARIO}))
    assert [nom for nom, _ in evenements] == ["etape", "reponse"]
    assert evenements[-1][1]["reponse"]["type"] == "choix_commune" and faux.requetes == []


@pytest.mark.parametrize(
    ("corps", "code"),
    [
        ({"question": "x" * 501}, "question_trop_longue"),
        ({"question": "   "}, "question_vide"),
        ({"question": "Les écoles ?", "commune": "nulle"}, "commune_inconnue"),
        ({"question": 12}, "requete_invalide"),
    ],
)
def test_stream_refuses_before_opening_with_a_real_422(corps, code):
    client, faux, journal, _ = _client()
    with client:
        reponse = _flux(client, corps)
    assert reponse.headers["content-type"] == "application/json"  # no stream opened
    _erreur(reponse, code)
    assert faux.requetes == []
    if code != "requete_invalide":
        assert [ligne.issue for ligne in journal.lignes] == [code]  # logged once


@pytest.mark.parametrize(
    ("script", "kwargs", "code"),
    [
        ([_panne], {}, "llm_indisponible"),
        ([], {"plafond_usd": 0.0}, "plafond_atteint"),
    ],
)
def test_stream_failure_after_opening_is_an_erreur_event(script, kwargs, code):
    client, _, _, _ = _client(script, **kwargs)
    with client:
        reponse = _flux(client, {"question": "Les écoles ?", "commune": "fictiville"})
    assert reponse.status_code == 200  # already sent when the agent fails
    nom, data = _evenements(reponse)[-1]
    assert nom == "erreur"
    assert data["erreur"] == {"code": code, "message": MESSAGES_ERREUR[code]}
    assert data["coulisses"]["erreur"] == code


def test_stream_unexpected_exception_is_an_erreur_event_without_detail():
    def bogue(requete):
        raise RuntimeError("secret internal detail")

    client, _, journal, _ = _client([bogue])
    with client:
        reponse = _flux(client, {"question": "Les écoles ?", "commune": "fictiville"})
    nom, data = _evenements(reponse)[-1]
    assert nom == "erreur" and data["erreur"]["code"] == "erreur_interne"
    assert "secret" not in reponse.text and "RuntimeError" not in reponse.text
    assert journal.lignes[0].issue == "erreur_interne"


# --- GET /api/couverture and /api/points ---


def test_coverage_lists_communes_with_their_period_and_what_is_not_covered(api):
    client, _, _, _ = api
    corps = client.get("/api/couverture").json()
    fictiville = next(c for c in corps["communes"] if c["commune"] == "fictiville")
    assert fictiville["premiere_seance"] == "2031-03-03"
    assert fictiville["derniere_seance"] == "2031-06-09"
    assert corps["non_couvert"] == [
        {"id": "cpas", "libelle": "Conseil de l'action sociale du CPAS"}
    ]


def test_point_is_served_whole_with_its_session_for_verifier(api):
    client, _, _, _ = api
    reponse = client.get(f"/api/points/{ECOLE_SUBSIDE.id}")  # the id holds slashes
    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["paragraphes"] == ECOLE_SUBSIDE.paragraphes
    assert corps["institution"] == "Conseil communal de Fictiville"
    assert corps["date"] == "2031-03-03" and corps["statut"] == "Décision"
    assert corps["url"] == ECOLE_SUBSIDE.url
    assert corps["url_seance"] == CORPUS.seance_de(ECOLE_SUBSIDE).url


def test_unknown_point_is_a_404(api):
    client, _, _, _ = api
    _erreur(client.get("/api/points/fictiville/decisions/nulle-part"), "point_inconnu")
