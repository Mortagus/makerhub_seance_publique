"""Costs: prices in `config/tarifs.toml`, the log `data/logs/couts.jsonl`
(one JSON line per event, never any content) and the spending cap.

Every cost shown is indicative: computed from prices noted by hand on a
given date (`Tarifs.date_releve`), not read from the Anthropic Console.
"""

from __future__ import annotations

import datetime as dt
import json
import tomllib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from seance_publique.reponses import CodeErreur, Motif, TypeReponse


class LigneIndexation(BaseModel):
    horodatage: dt.datetime
    origine: Literal["indexation"] = "indexation"
    modele: str
    appareil: str
    fragments: int
    duree_s: float
    cout_usd: float = 0.0  # local model: no API call


def ajouter_au_journal(journal: Path, ligne: BaseModel) -> None:
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("a", encoding="utf-8") as f:
        f.write(ligne.model_dump_json() + "\n")


# --- Prices ---


class Usage(BaseModel):
    """Tokens of one LLM call, as the API reports them."""

    model_config = ConfigDict(frozen=True)

    entree: int = 0  # uncached input
    sortie: int = 0
    lecture_cache: int = 0
    ecriture_cache: int = 0


class TarifModele(BaseModel):
    """USD per million tokens."""

    model_config = ConfigDict(extra="forbid")

    entree: float = Field(ge=0)
    sortie: float = Field(ge=0)
    ecriture_cache: float = Field(ge=0)
    lecture_cache: float = Field(ge=0)

    def cout(self, usage: Usage) -> float:
        return (
            usage.entree * self.entree
            + usage.sortie * self.sortie
            + usage.ecriture_cache * self.ecriture_cache
            + usage.lecture_cache * self.lecture_cache
        ) / 1_000_000


class TarifsInvalides(Exception):
    """`config/tarifs.toml` is missing or invalid: the application does not start."""


class Tarifs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date_releve: dt.date
    modeles: dict[str, TarifModele] = Field(min_length=1)

    def cout(self, modele: str, usage: Usage) -> float | None:
        """Indicative cost; None for a model missing from the table ("inconnu")."""
        tarif = self.modeles.get(modele)
        return None if tarif is None else tarif.cout(usage)

    def cout_plafond(self, modele: str, usage: Usage) -> float:
        """Cost counted against the cap: an unknown model is counted at the
        highest price of the table, field by field (prudent)."""
        tarif = self.modeles.get(modele)
        if tarif is None:
            tarifs = self.modeles.values()
            tarif = TarifModele(
                entree=max(t.entree for t in tarifs),
                sortie=max(t.sortie for t in tarifs),
                ecriture_cache=max(t.ecriture_cache for t in tarifs),
                lecture_cache=max(t.lecture_cache for t in tarifs),
            )
        return tarif.cout(usage)


def charger_tarifs(chemin: Path) -> Tarifs:
    try:
        with chemin.open("rb") as f:
            return Tarifs.model_validate(tomllib.load(f))
    except FileNotFoundError as e:
        raise TarifsInvalides(f"Fichier des tarifs introuvable : {chemin}.") from e
    except (tomllib.TOMLDecodeError, ValidationError) as e:
        raise TarifsInvalides(f"Fichier des tarifs invalide ({chemin}) : {e}") from e


# --- One line per question ---


class AppelJournal(BaseModel):
    modele: str
    entree: int
    sortie: int
    lecture_cache: int
    ecriture_cache: int
    cout_usd: float | None  # None: model missing from the price table
    cout_plafond_usd: float


Origine = Literal["api", "cli", "evaluation"]


class LigneQuestion(BaseModel):
    """No question, no fragment, no answer: counts and outcome only."""

    horodatage: dt.datetime
    origine: Origine
    campagne: str | None = None
    modele: str
    appels: list[AppelJournal]
    cout_usd: float | None
    cout_plafond_usd: float
    duree_s: float
    issue: TypeReponse | CodeErreur  # response type, or error code
    motif: Motif | None = None  # refusal reason


class LigneJugement(BaseModel):
    """One call of the LLM judge (`evaluer --juger-llm`): counts only, never content.

    `campagne_jugee`, not `campagne`: the cost of a campaign, cross-checked
    against this log, must not include the cost of judging it afterwards.
    """

    horodatage: dt.datetime
    origine: Literal["jugement"] = "jugement"
    campagne_jugee: str
    modele: str
    appels: list[AppelJournal]
    cout_usd: float | None
    cout_plafond_usd: float
    duree_s: float


class JournalCouts:
    """Appends to the log and keeps the total spent, for the cap.

    `chemin=None` keeps everything in memory (tests). The total is read from
    the log once, then kept up to date in memory (architecture ticket, 8).
    """

    def __init__(self, chemin: Path | None, plafond_usd: float):
        self.chemin = chemin
        self.plafond_usd = plafond_usd
        self.lignes: list[LigneQuestion | LigneJugement] = []
        self._depense = _depense_du_journal(chemin) if chemin else 0.0

    @property
    def depense_usd(self) -> float:
        return self._depense

    def plafond_atteint(self, en_cours_usd: float = 0.0) -> bool:
        """`en_cours_usd`: what the current question has already spent."""
        return self._depense + en_cours_usd >= self.plafond_usd

    def ajouter(self, ligne: LigneQuestion | LigneJugement) -> None:
        self.lignes.append(ligne)
        self._depense += ligne.cout_plafond_usd
        if self.chemin:
            ajouter_au_journal(self.chemin, ligne)


class JournalInvalide(Exception):
    """A line of the cost log cannot be read: the application does not start.

    Skipping the line would under-estimate the spending, so the cap could be
    exceeded; the message says which line to repair.
    """


def _depense_du_journal(chemin: Path) -> float:
    if not chemin.exists():
        return 0.0
    total = 0.0
    with chemin.open(encoding="utf-8") as f:
        for numero, ligne in enumerate(f, start=1):
            if not ligne.strip():
                continue
            try:
                donnees = json.loads(ligne)
                montant = donnees.get("cout_plafond_usd", donnees.get("cout_usd"))
                total += float(montant or 0.0)
            except (json.JSONDecodeError, AttributeError, TypeError, ValueError) as e:
                raise JournalInvalide(
                    f"Journal des coûts illisible ({chemin}, ligne {numero}) : {e}"
                ) from e
    return total
