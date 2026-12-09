"""Verbatim citation check (docs/Conception_technique.md §4, ADR 0002).

`trouver_extrait` is a pure domain function: no LLM, no FastAPI, no ChromaDB.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from seance_publique.corpus import Point


class Extrait(BaseModel):
    """The cited passage as it stands in the corpus, never the LLM's version."""

    model_config = ConfigDict(frozen=True)

    texte: str
    debut: int  # offsets in Point.texte (paragraphs joined by "\n\n")
    fin: int
    paragraphe: int  # index of the paragraph where the excerpt starts
    nb_mots: int

    @property
    def court(self) -> bool:
        """Short passage: kept, but flagged in the trace and the evaluation."""
        return self.nb_mots < MIN_MOTS_SIGNAL


# Validated limits (citation ticket, decision 4), to tune after evaluation.
MAX_MOTS = 80  # longer passage: rejected
MIN_MOTS_SIGNAL = 5  # shorter passage: accepted but flagged

_EQUIVALENTS = {"’": "'", "‘": "'", "–": "-", "—": "-", "…": "..."}
_GUILLEMETS = frozenset('«»“”"')


def _forme_de_comparaison(texte: str) -> tuple[str, list[int]]:
    """Comparison form, plus for each of its characters the source position.

    Built character by character so the mapping survives any length change
    (`"İ".lower()` is two characters).
    """
    sortie: list[str] = []
    origines: list[int] = []
    for i, c in enumerate(texte):
        if c.isspace():
            # Any Unicode space or line break: one space, runs collapsed,
            # none right after a quote.
            if sortie and sortie[-1] not in (" ", '"'):
                sortie.append(" ")
                origines.append(i)
            continue
        if c in _GUILLEMETS:
            # French quotes come with spaces inside, an LLM writes them without.
            if sortie and sortie[-1] == " ":
                sortie.pop()
                origines.pop()
            sortie.append('"')
            origines.append(i)
            continue
        for d in _EQUIVALENTS.get(c, c).lower():
            sortie.append(d)
            origines.append(i)
    return "".join(sortie), origines


def _sur_bords_de_mots(forme: str, position: int, longueur: int) -> bool:
    """False when the match cuts a word: "approuve" inside "désapprouve".

    Like regex \\b: a cut is a letter or digit on both sides of the edge.
    """
    fin = position + longueur
    coupe_au_debut = position > 0 and forme[position - 1].isalnum() and forme[position].isalnum()
    coupe_a_la_fin = fin < len(forme) and forme[fin - 1].isalnum() and forme[fin].isalnum()
    return not (coupe_au_debut or coupe_a_la_fin)


def _compter(forme: str) -> int:
    # Quotes are glued to their neighbours in the comparison form: split there too.
    return len(forme.replace('"', " ").split())


def forme_de_comparaison(texte: str) -> str:
    """The form `trouver_extrait` compares: case, quotes, dashes and spaces ignored."""
    return _forme_de_comparaison(texte)[0]


def compter_mots(passage: str) -> int:
    """Words of a passage, counted as `trouver_extrait` counts them."""
    return _compter(_forme_de_comparaison(passage)[0])


def trouver_extrait(point: Point, passage: str) -> Extrait | None:
    texte = point.texte
    forme, origines = _forme_de_comparaison(texte)
    cherche, _ = _forme_de_comparaison(passage)
    cherche = cherche.strip()
    nb_mots = _compter(cherche)
    if nb_mots == 0 or nb_mots > MAX_MOTS:
        return None
    position = forme.find(cherche)
    while position != -1 and not _sur_bords_de_mots(forme, position, len(cherche)):
        position = forme.find(cherche, position + 1)
    if position == -1:
        return None
    debut = origines[position]
    fin = origines[position + len(cherche) - 1] + 1
    return Extrait(
        texte=texte[debut:fin],
        debut=debut,
        fin=fin,
        paragraphe=texte.count("\n\n", 0, debut),
        nb_mots=nb_mots,
    )


def extrait_de_secours(point: Point, texte_fragment: str) -> Extrait | None:
    """The citation of an entry built by the code (option C, safety net).

    The passage the search returned for the point, cut to `MAX_MOTS` words and
    checked like any other; if it is not found in the point, the first
    `MAX_MOTS` words of the point. None only if neither is found.
    """
    for candidat in (texte_fragment, point.texte):
        mots = candidat.split()
        n = MAX_MOTS
        while n > 0 and compter_mots(" ".join(mots[:n])) > MAX_MOTS:
            n -= 1
        extrait = trouver_extrait(point, " ".join(mots[:n]))
        if extrait is not None:
            return extrait
    return None
