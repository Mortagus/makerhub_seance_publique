"""The corpus: sessions (Seance) and agenda items (Point), loaded in memory.

`data/processed/<commune>/{seances,points}.jsonl` is the source of truth
(docs/Conception_technique.md §2); the search index is derived from it.
`paragraphes` is the reference text for verbatim citation checks: it is
normalised once at ingestion and never touched again.
"""

from __future__ import annotations

import datetime as dt
import json
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# Display names; no Institution entity in V0 (data model ticket, decision 5).
NOMS_COMMUNES: dict[str, str] = {
    "hannut": "Hannut",
    "helecine": "Hélécine",
    "lincent": "Lincent",
    "braives": "Braives",
    "wasseiges": "Wasseiges",
}

# Labels as published by Délibérations.be (state badge of each point page).
Statut = Literal["Décision", "Projet de décision"]


class Seance(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str  # "<commune>/<slug>", e.g. "hannut/22-janvier-2026-19-45"
    commune: str
    date: dt.date
    heure: dt.time
    statut: Statut
    nb_points_annonces: int
    url: str


class Point(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str  # canonical path "<commune>/decisions/<seance>/<slug>"
    seance_id: str
    numero: int
    intitule: str = Field(min_length=1)
    matiere: str | None = None
    expose: str | None = None
    paragraphes: list[str]
    url: str

    @property
    def texte(self) -> str:
        return "\n\n".join(self.paragraphes)


def matieres_presentes(points: Iterable[Point]) -> list[str]:
    """Sorted distinct subjects; points without a subject are skipped."""
    matieres: set[str] = set()
    for p in points:
        if p.matiere is not None:
            matieres.add(p.matiere)
    return sorted(matieres)


def matieres_par_frequence(points: Iterable[Point]) -> list[str]:
    """Distinct subjects, most frequent first, ties in alphabetical order."""
    compte = Counter(p.matiere for p in points if p.matiere is not None)
    return sorted(compte, key=lambda m: (-compte[m], m))


def nom_commune(commune: str) -> str:
    return NOMS_COMMUNES.get(commune, commune.capitalize())


# Names starting with a mute h take the elision ("d'Hélécine"); an aspirated
# h does not ("de Hannut"), so the h case is listed rather than guessed.
NOMS_H_MUET = frozenset({"Hélécine"})
VOYELLES = frozenset("AEIOUYÂÀÉÈÊÎÏÔÛÜaeiouyâàéèêîïôûü")


def de_nom(nom: str) -> str:
    """French preposition "de" before a place name: « de Hannut », « d'Hélécine »."""
    if nom[:1] in VOYELLES or nom in NOMS_H_MUET:
        return f"d'{nom}"
    return f"de {nom}"


def institution(commune: str) -> str:
    return f"Conseil communal {de_nom(nom_commune(commune))}"


class AliasEnDouble(ValueError):
    """Two points share the short alias the LLM sees: the corpus cannot be used."""


@dataclass(frozen=True)
class Corpus:
    seances: dict[str, Seance]
    points: dict[str, Point]

    def seance_de(self, point: Point) -> Seance:
        return self.seances[point.seance_id]

    def points_de(self, seance_id: str) -> list[Point]:
        return sorted(
            (p for p in self.points.values() if p.seance_id == seance_id),
            key=lambda p: p.numero,
        )

    def matieres(self) -> list[str]:
        return matieres_presentes(self.points.values())

    def alias_des_points(self) -> dict[str, str]:
        """Point id -> the short alias the LLM reads and writes (D8).

        `<commune>-<date ISO>-<number>`, e.g. `hannut-2026-10-15-28`: about 9
        tokens instead of about 79 for the canonical path, which the LLM
        sometimes truncated. Stable from one question to the next.

        Raises:
            AliasEnDouble: two points would share an alias (two sessions of a
                commune on the same day, for instance): the time must then be
                added to the alias, never two points mixed up silently.
        """
        alias: dict[str, str] = {}
        points_par_alias: dict[str, str] = {}
        for point in self.points.values():
            seance = self.seance_de(point)
            nom = f"{seance.commune}-{seance.date.isoformat()}-{point.numero}"
            if nom in points_par_alias:
                raise AliasEnDouble(
                    f"Alias {nom} partagé par {points_par_alias[nom]} et {point.id}"
                )
            points_par_alias[nom] = point.id
            alias[point.id] = nom
        return alias

    def matieres_par_commune(self) -> dict[str, list[str]]:
        """Subjects of each commune, most frequent first."""
        par_commune: dict[str, list[Point]] = {}
        for point in self.points.values():
            par_commune.setdefault(self.seance_de(point).commune, []).append(point)
        return {commune: matieres_par_frequence(points) for commune, points in par_commune.items()}


def _lire_jsonl[M: BaseModel](path: Path, model: type[M]) -> list[M]:
    with path.open(encoding="utf-8") as f:
        return [model.model_validate_json(line) for line in f if line.strip()]


def ecrire_jsonl(path: Path, items: Sequence[BaseModel]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for item in items:
            f.write(item.model_dump_json() + "\n")


def charger_corpus(processed_dir: Path) -> Corpus:
    """Load every commune found under `processed_dir`."""
    seances: dict[str, Seance] = {}
    points: dict[str, Point] = {}
    for commune_dir in sorted(p for p in processed_dir.iterdir() if p.is_dir()):
        for s in _lire_jsonl(commune_dir / "seances.jsonl", Seance):
            seances[s.id] = s
        for p in _lire_jsonl(commune_dir / "points.jsonl", Point):
            points[p.id] = p
    orphelins = [p.id for p in points.values() if p.seance_id not in seances]
    if orphelins:
        raise ValueError(f"Points sans séance dans le corpus : {orphelins[:3]}")
    corpus = Corpus(seances=seances, points=points)
    corpus.alias_des_points()  # fails loudly now rather than during a question
    return corpus


# --- Coverage register (agent tools ticket, decision 6) ---


class CouvertureCommune(BaseModel):
    commune: str
    nom: str
    institution: str
    premiere_seance: dt.date
    derniere_seance: dt.date
    nb_seances: int
    nb_points: int
    seances_incompletes: list[str]  # ids of sessions with fewer points than announced


class NonCouvert(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    libelle: str


class Couverture(BaseModel):
    communes: list[CouvertureCommune]
    non_couvert: list[NonCouvert]


def charger_non_couvert(path: Path) -> list[NonCouvert]:
    return [NonCouvert.model_validate(e) for e in json.loads(path.read_text(encoding="utf-8"))]


def calculer_couverture(corpus: Corpus, non_couvert: list[NonCouvert]) -> Couverture:
    par_commune: dict[str, list[Seance]] = {}
    for s in corpus.seances.values():
        par_commune.setdefault(s.commune, []).append(s)
    nb_points_par_seance: dict[str, int] = {}
    for p in corpus.points.values():
        nb_points_par_seance[p.seance_id] = nb_points_par_seance.get(p.seance_id, 0) + 1

    communes = []
    for commune, seances in sorted(par_commune.items()):
        seances.sort(key=lambda s: s.date)
        communes.append(
            CouvertureCommune(
                commune=commune,
                nom=nom_commune(commune),
                institution=institution(commune),
                premiere_seance=seances[0].date,
                derniere_seance=seances[-1].date,
                nb_seances=len(seances),
                nb_points=sum(nb_points_par_seance.get(s.id, 0) for s in seances),
                seances_incompletes=[
                    s.id
                    for s in seances
                    if nb_points_par_seance.get(s.id, 0) < s.nb_points_annonces
                ],
            )
        )
    return Couverture(communes=communes, non_couvert=non_couvert)
