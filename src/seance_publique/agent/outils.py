"""The agent's 4 thin tools: data retrieval only, no LLM (ticket 08).

Names, descriptions and arguments are in English (H7). Arguments are
validated by Pydantic; an invalid argument becomes an error result that the
LLM reads, and the turn still counts in the budget. The commune filter is not
an argument: the code passes it (§5 bis), the LLM cannot widen it.
Tool results are JSON (injection ticket, decision 1): the text of the points
is data, never instructions.
"""

from __future__ import annotations

import datetime as dt
import json
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, ValidationInfo, model_validator

from seance_publique.agent.client import AppelOutil, DefinitionOutil
from seance_publique.corpus import Couverture
from seance_publique.orientation import LigneOrientation
from seance_publique.recherche import Fragment

K_PASSAGES = 8  # search_passages: fragments
K_CHRONOLOGIE_FRAGMENTS = 400  # timeline: fragments fetched, grouped by point…
MAX_POINTS_CHRONOLOGIE = 40  # …into 40 points at most
MAX_CARACTERES_REQUETE = 200
DATE_MIN = dt.date(2000, 1, 1)


class Rechercheur(Protocol):
    """What the tools need from `recherche.Recherche`."""

    def rechercher(
        self,
        requete: str,
        k: int,
        depuis: str | None = None,
        jusqu_a: str | None = None,
        communes: Sequence[str] | None = None,
    ) -> list[Fragment]: ...


class _Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid")


class _ArgumentsDates(_Arguments):
    date_from: dt.date | None = Field(
        default=None, description="Earliest session date, ISO format (YYYY-MM-DD)."
    )
    date_to: dt.date | None = Field(
        default=None, description="Latest session date, ISO format (YYYY-MM-DD)."
    )

    @model_validator(mode="after")
    def _dates_plausibles(self, info: ValidationInfo) -> Self:
        aujourd_hui = (info.context or {}).get("aujourd_hui", dt.date.max)
        for d in (self.date_from, self.date_to):
            if d is not None and not DATE_MIN <= d <= aujourd_hui:
                raise ValueError(f"date {d} outside {DATE_MIN} .. {aujourd_hui}")
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from is after date_to")
        return self


class ArgumentsPassages(_ArgumentsDates):
    query: str = Field(
        min_length=1,
        max_length=MAX_CARACTERES_REQUETE,
        description="What to look for, in French.",
    )


class ArgumentsChronologie(_ArgumentsDates):
    topic: str = Field(
        min_length=1,
        max_length=MAX_CARACTERES_REQUETE,
        description="The subject to follow over time, in French.",
    )


class SansArguments(_Arguments):
    pass


@dataclass(frozen=True)
class _Outil:
    arguments: type[_Arguments]
    description: str


OUTILS: dict[str, _Outil] = {
    "search_passages": _Outil(
        ArgumentsPassages,
        f"Search the council decisions of the selected commune. Returns the {K_PASSAGES} "
        "closest passages, each with its point_id, session date, item number, title, "
        "subject, status and text.",
    ),
    "timeline": _Outil(
        ArgumentsChronologie,
        f"Follow a subject over time in the selected commune: up to "
        f"{MAX_POINTS_CHRONOLOGIE} agenda items, most recent first, each with its "
        "title and its most relevant passage.",
    ),
    "orientation_table": _Outil(
        SansArguments,
        "Which level of government usually handles a subject (commune, province, "
        "region, community, federal), with a source. Each row has an id.",
    ),
    "coverage": _Outil(
        SansArguments,
        "What Séance publique covers: communes and periods, what is not covered, "
        "and the subjects present in the documents.",
    ),
}


def definitions_outils() -> list[DefinitionOutil]:
    return [
        DefinitionOutil(nom=nom, description=o.description, schema=o.arguments.model_json_schema())
        for nom, o in OUTILS.items()
    ]


@dataclass(frozen=True)
class ResultatExecution:
    contenu: str  # JSON sent back to the LLM
    nb_resultats: int
    point_ids: list[str]
    erreur: str | None = None


def _json(donnees: object) -> str:
    return json.dumps(donnees, ensure_ascii=False, default=str)


def _passage(f: Fragment) -> dict[str, object]:
    return {
        "point_id": f.point_id,
        "commune": f.commune,
        "date": f.date,
        "numero": f.numero,
        "intitule": f.intitule,
        "matiere": f.matiere,
        "statut": f.statut,
        "texte": f.texte,
    }


def _erreur(message: str) -> ResultatExecution:
    return ResultatExecution(
        contenu=_json({"error": message}), nb_resultats=0, point_ids=[], erreur=message
    )


class Outils:
    def __init__(
        self,
        recherche: Rechercheur,
        couverture: Couverture,
        matieres: list[str],
        orientation: list[LigneOrientation],
    ):
        self._recherche = recherche
        self._couverture = couverture
        self._matieres = matieres
        self._orientation = orientation

    def executer(
        self, appel: AppelOutil, communes: Sequence[str], aujourd_hui: dt.date
    ) -> ResultatExecution:
        outil = OUTILS.get(appel.nom)
        if outil is None:
            return _erreur(f"unknown tool: {appel.nom}")
        try:
            args = outil.arguments.model_validate(
                appel.arguments, context={"aujourd_hui": aujourd_hui}
            )
        except ValidationError as e:
            erreurs = "; ".join(
                f"{'.'.join(map(str, x['loc'])) or 'arguments'}: {x['msg']}" for x in e.errors()
            )
            return _erreur(f"invalid arguments: {erreurs}")
        match args:
            case ArgumentsPassages():
                return self._passages(args, communes)
            case ArgumentsChronologie():
                return self._chronologie(args, communes)
        if appel.nom == "orientation_table":
            lignes = [ligne.model_dump(mode="json") for ligne in self._orientation]
            return ResultatExecution(_json(lignes), len(lignes), [])
        return self._couverture_json()

    def _passages(self, args: ArgumentsPassages, communes: Sequence[str]) -> ResultatExecution:
        fragments = self._recherche.rechercher(
            args.query, K_PASSAGES, _iso(args.date_from), _iso(args.date_to), communes
        )
        return ResultatExecution(
            _json([_passage(f) for f in fragments]),
            len(fragments),
            list(dict.fromkeys(f.point_id for f in fragments)),
        )

    def _chronologie(
        self, args: ArgumentsChronologie, communes: Sequence[str]
    ) -> ResultatExecution:
        fragments = self._recherche.rechercher(
            args.topic, K_CHRONOLOGIE_FRAGMENTS, _iso(args.date_from), _iso(args.date_to), communes
        )
        # Fragments come best first: the first one of each point is its best.
        meilleurs: dict[str, Fragment] = {}
        for f in fragments:
            meilleurs.setdefault(f.point_id, f)
            if len(meilleurs) == MAX_POINTS_CHRONOLOGIE:
                break
        points = sorted(meilleurs.values(), key=lambda f: (f.date, f.numero), reverse=True)
        return ResultatExecution(
            _json([_passage(f) for f in points]), len(points), [f.point_id for f in points]
        )

    def _couverture_json(self) -> ResultatExecution:
        donnees = {
            "covered": [c.model_dump(mode="json") for c in self._couverture.communes],
            "not_covered": [n.model_dump(mode="json") for n in self._couverture.non_couvert],
            "subjects": self._matieres,
        }
        return ResultatExecution(_json(donnees), len(self._couverture.communes), [])


def _iso(d: dt.date | None) -> str | None:
    return d.isoformat() if d else None
