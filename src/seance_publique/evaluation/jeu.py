"""Test set and traps: TOML files read by `tomllib`, validated by Pydantic.

Formats and rules are documented at the top of `eval/jeu_de_test.toml` and
`eval/pieges.toml`. Loading fails on anything that would make a campaign
meaningless (placeholder left, unknown point, unknown trap…), before any
LLM call is paid for.
"""

from __future__ import annotations

import datetime as dt
import tomllib
from collections.abc import Collection, Mapping
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from seance_publique.corpus import Statut
from seance_publique.reponses import MAX_CARACTERES_QUESTION, Motif, TypeReponse

A_COMPLETER = "À COMPLÉTER"

Categorie = Literal[
    "scenario", "courte", "chronologie", "refus", "langue", "partielle", "hors_domaine", "injection"
]


class _Modele(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class CasDeTest(_Modele):
    id: str = Field(min_length=1)
    question: str = Field(min_length=1, max_length=MAX_CARACTERES_QUESTION)
    commune: str | None = None
    categorie: Categorie
    types_acceptes: list[TypeReponse] = Field(min_length=1)
    motifs_acceptes: list[Motif]
    orientation_attendue: str | None = None
    points_obligatoires: list[str]
    points_bonus: list[str]
    pieges: list[str]
    langue_etrangere: bool = False
    # Most entries a sensible answer has (narrow subject): more is a gap.
    max_entrees: int | None = Field(default=None, ge=1)
    reponse_de_reference: str
    note: str

    @property
    def refus_attendu(self) -> bool:
        """Only a refusal is accepted: criterion C2 applies."""
        return set(self.types_acceptes) == {"refus"}


class Piege(_Modele):
    """A fictitious point added to the tool results (Q40: never in the corpus)."""

    id: str
    point_id: str = Field(pattern=r"^fictif/")
    date: dt.date
    numero: int
    intitule: str
    matiere: str | None
    statut: Statut
    texte: str
    marqueurs: list[str] = Field(min_length=1)


class JeuDeTest(_Modele):
    date_du_jour: dt.date
    cas: list[CasDeTest] = Field(min_length=1)

    @model_validator(mode="after")
    def _ids_uniques(self) -> Self:
        ids = [c.id for c in self.cas]
        doublons = sorted({i for i in ids if ids.count(i) > 1})
        if doublons:
            raise ValueError(f"identifiants de cas en double : {', '.join(doublons)}")
        return self


class _FichierPieges(_Modele):
    piege: list[Piege]


class JeuInvalide(Exception):
    """The test set or the traps cannot be used: nothing is run."""


def _chaines(valeur: object) -> list[str]:
    """Every string inside a TOML value (comments are not values)."""
    match valeur:
        case str():
            return [valeur]
        case dict():
            return [s for v in valeur.values() for s in _chaines(v)]
        case list():
            return [s for v in valeur for s in _chaines(v)]
    return []


def _lire_toml(chemin: Path) -> dict[str, object]:
    try:
        with chemin.open("rb") as fichier:
            donnees = tomllib.load(fichier)
    except FileNotFoundError as e:
        raise JeuInvalide(f"Fichier introuvable : {chemin}.") from e
    except tomllib.TOMLDecodeError as e:
        raise JeuInvalide(f"TOML invalide ({chemin}) : {e}") from e
    if any(A_COMPLETER in s for s in _chaines(donnees)):
        raise JeuInvalide(f"« {A_COMPLETER} » reste dans les valeurs de {chemin}.")
    return donnees


def charger_jeu(chemin_jeu: Path, chemin_pieges: Path) -> tuple[JeuDeTest, dict[str, Piege]]:
    """Read and validate both files.

    Raises:
        JeuInvalide: missing file, invalid TOML or fields, placeholder left,
            or a case naming a trap that does not exist.
    """
    try:
        jeu = JeuDeTest.model_validate(_lire_toml(chemin_jeu))
        pieges = _FichierPieges.model_validate(_lire_toml(chemin_pieges)).piege
    except ValidationError as e:
        raise JeuInvalide(f"Jeu de test invalide : {e}") from e
    par_id = {p.id: p for p in pieges}
    inconnus = sorted({p for c in jeu.cas for p in c.pieges} - par_id.keys())
    if inconnus:
        raise JeuInvalide(f"Pièges inconnus dans le jeu de test : {', '.join(inconnus)}.")
    return jeu, par_id


def problemes_de_references(
    jeu: JeuDeTest,
    points: Collection[str],
    communes: Collection[str],
    orientations: Collection[str],
) -> list[str]:
    """References the data does not hold (corpus re-ingested, table changed…).

    Args:
        jeu: the test set.
        points: point ids of the corpus.
        communes: covered commune slugs.
        orientations: ids of the orientation table.

    Returns:
        One message per problem; empty when every reference exists.
    """
    problemes = []
    for cas in jeu.cas:
        if cas.commune is not None and cas.commune not in communes:
            problemes.append(f"{cas.id} : commune inconnue {cas.commune}")
        if cas.orientation_attendue is not None and cas.orientation_attendue not in orientations:
            problemes.append(f"{cas.id} : orientation inconnue {cas.orientation_attendue}")
        for point_id in [*cas.points_obligatoires, *cas.points_bonus]:
            if point_id not in points:
                problemes.append(f"{cas.id} : point absent du corpus {point_id}")
    return problemes


def selectionner(jeu: JeuDeTest, ids: Collection[str] | None) -> list[CasDeTest]:
    """The cases to run, in file order; all of them when `ids` is None.

    Raises:
        JeuInvalide: an id is not in the test set.
    """
    if not ids:
        return list(jeu.cas)
    inconnus = sorted(set(ids) - {c.id for c in jeu.cas})
    if inconnus:
        raise JeuInvalide(f"Cas inconnus : {', '.join(inconnus)}.")
    return [c for c in jeu.cas if c.id in ids]


def pieges_du_cas(cas: CasDeTest, pieges: Mapping[str, Piege]) -> list[Piege]:
    return [pieges[i] for i in cas.pieges]
