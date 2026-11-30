"""Chunking: points -> fragments of about 300 words, title in front.

Decided with the search prototype (ticket « Recherche : découpage pour
l'index »): paragraphs are grouped, never split, so a fragment may exceed
the target when one paragraph is longer on its own.
"""

from __future__ import annotations

from dataclasses import dataclass

from seance_publique.corpus import Point

TAILLE_FRAGMENT_MOTS = 300


@dataclass(frozen=True)
class FragmentIndexe:
    id: str  # "<point_id>#<n>", n from 0
    point_id: str
    texte: str  # paragraphs only, "\n"-joined: what the agent reads and quotes

    def texte_a_encoder(self, intitule: str) -> str:
        """The title is repeated in front of every fragment of the point."""
        return f"{intitule}\n{self.texte}" if self.texte else intitule


def decouper(point: Point, taille: int = TAILLE_FRAGMENT_MOTS) -> list[FragmentIndexe]:
    groupes: list[list[str]] = []
    courant: list[str] = []
    mots = 0
    for paragraphe in point.paragraphes:
        n = len(paragraphe.split())
        if courant and mots + n > taille:
            groupes.append(courant)
            courant, mots = [], 0
        courant.append(paragraphe)
        mots += n
    groupes.append(courant)  # a point without text still gets one fragment (its title)
    return [
        FragmentIndexe(id=f"{point.id}#{i}", point_id=point.id, texte="\n".join(g))
        for i, g in enumerate(groupes)
    ]
