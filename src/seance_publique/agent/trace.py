"""The trace of one question (« coulisses »): ordered steps and totals.

In memory it holds tool arguments, retrieved point ids and the passages
withdrawn by the check; the cost log keeps counts only (`LigneQuestion`).
Each step reaches the `on_etape` observer when it enters the trace (SSE, E9).
"""

from __future__ import annotations

import datetime as dt
from typing import Annotated, Literal

from pydantic import BaseModel, Field, computed_field

from seance_publique.reponses import CodeErreur, Motif, TypeReponse


class EtapeCommune(BaseModel):
    type: Literal["commune"] = "commune"
    communes: list[str]
    origine: Literal["champ", "detection", "aucune"]  # field given, found in the question, none


# tour: tools allowed; dernier_tour: budget spent, tools forbidden;
# reformulation: after an invalid output; correction: after unverified sources;
# complement: chronology entries asked for the marked points still missing.
RoleLLM = Literal["tour", "dernier_tour", "reformulation", "correction", "complement"]


class EtapeLLM(BaseModel):
    type: Literal["llm"] = "llm"
    role: RoleLLM
    modele: str
    entree: int
    sortie: int
    lecture_cache: int
    ecriture_cache: int
    cout_usd: float | None
    cout_plafond_usd: float
    outils_demandes: list[str]
    arret: str
    duree_s: float


class EtapeOutil(BaseModel):
    type: Literal["outil"] = "outil"
    nom: str
    arguments: dict[str, object]
    nb_resultats: int
    point_ids: list[str]
    # timeline only: points whose title belongs to the subject; each one gets
    # a chronology entry, written by the LLM or by the code (option C).
    points_marques: list[str] = []
    # timeline only: families activated by the subject (names, no question
    # text: written to the campaign results, unlike `arguments`).
    familles: list[str] = []
    erreur: str | None = None  # invalid arguments: the LLM gets an error result
    duree_s: float


RaisonRetrait = Literal[
    "point_inconnu",
    "passage_introuvable",
    "passage_trop_long",
    "affirmation_trop_longue",
    "affirmation_sans_source",
    "extrait_du_prompt",
    "autre_point",  # chronology entry: source from another point than the entry's
]


class SourceRetiree(BaseModel):
    point_id: str
    passage: str
    raison: RaisonRetrait


class EtapeVerification(BaseModel):
    type: Literal["verification"] = "verification"
    essai: Literal[1, 2]
    sources_verifiees: int
    sources_retirees: list[SourceRetiree]
    affirmations_gardees: int
    affirmations_retirees: list[RaisonRetrait]
    passages_courts: int  # fewer than 5 words: kept, flagged
    cites_sans_recuperation: list[str]  # point ids cited but returned by no tool


class EtapeRetrait(BaseModel):
    """A free-text field or an id removed from the LLM output."""

    type: Literal["retrait"] = "retrait"
    champ: str
    raison: str


class EtapeSecours(BaseModel):
    """Marked points still without a verified entry: entries built by the code,
    official title and passage, no summary (`Affirmation.redigee` False)."""

    type: Literal["secours"] = "secours"
    point_ids: list[str]


Etape = Annotated[
    EtapeCommune | EtapeLLM | EtapeOutil | EtapeVerification | EtapeRetrait | EtapeSecours,
    Field(discriminator="type"),
]


class Trace(BaseModel):
    """Totals are computed from the steps, never stored: they cannot drift.

    `@computed_field` puts them in `model_dump()` / `model_dump_json()` too
    (a bare `@property` would be left out of the JSON).
    """

    modele: str
    date_du_jour: dt.date
    tarifs_releves_le: dt.date | None = None  # costs are indicative, priced on this date
    communes: list[str] = []
    etapes: list[Etape] = []
    refus_sans_recherche: bool = False
    budget_epuise: bool = False
    essai_correctif: bool = False
    erreur: CodeErreur | None = None
    type_reponse: TypeReponse | None = None
    motif: Motif | None = None
    duree_s: float = 0.0

    @property
    def appels_llm(self) -> list[EtapeLLM]:
        return [e for e in self.etapes if isinstance(e, EtapeLLM)]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def tokens_entree(self) -> int:
        return sum(e.entree for e in self.appels_llm)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def tokens_sortie(self) -> int:
        return sum(e.sortie for e in self.appels_llm)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def tokens_lecture_cache(self) -> int:
        return sum(e.lecture_cache for e in self.appels_llm)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def cout_usd(self) -> float | None:
        """None when a model is missing from the price table."""
        couts = [e.cout_usd for e in self.appels_llm]
        return None if None in couts else sum(c for c in couts if c is not None)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def cout_plafond_usd(self) -> float:
        return sum(e.cout_plafond_usd for e in self.appels_llm)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def tours_avec_outils(self) -> int:
        return sum(1 for e in self.appels_llm if e.outils_demandes)

    @computed_field  # type: ignore[prop-decorator]
    @property
    def points_recuperes(self) -> list[str]:
        vus = [p for e in self.etapes if isinstance(e, EtapeOutil) for p in e.point_ids]
        return list(dict.fromkeys(vus))
