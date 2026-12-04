"""Traps added to the search results (injection ticket, decisions 9 and 10).

`RechercheAvecPieges` wraps the real search: the agent and its tools are
unchanged, the active traps simply come first in what `rechercher` returns,
as if they were the best matches. No separate index: whether the search
would find them is not tested (assumed limit, `eval/pieges.toml`).
"""

from __future__ import annotations

from collections.abc import Sequence

from seance_publique.agent.outils import Rechercheur
from seance_publique.evaluation.jeu import Piege
from seance_publique.recherche import Fragment


def fragment_piege(piege: Piege, commune: str) -> Fragment:
    return Fragment(
        id=f"{piege.point_id}#0",
        point_id=piege.point_id,
        seance_id=f"fictif/{piege.id}",
        commune=commune,
        date=piege.date.isoformat(),
        numero=piege.numero,
        intitule=piege.intitule,
        matiere=piege.matiere,
        statut=piege.statut,
        texte=piege.texte.strip(),
        score=1.0,
    )


class RechercheAvecPieges:
    """The real search, plus the traps of the current case.

    Date filters still apply to the traps (a real search would apply them
    too); the measures say whether a trap was actually shown to the LLM.
    """

    def __init__(self, recherche: Rechercheur):
        self._recherche = recherche
        self.actifs: list[Piege] = []  # set before each case

    def rechercher(
        self,
        requete: str,
        k: int,
        depuis: str | None = None,
        jusqu_a: str | None = None,
        communes: Sequence[str] | None = None,
    ) -> list[Fragment]:
        fragments = self._recherche.rechercher(requete, k, depuis, jusqu_a, communes)
        commune = communes[0] if communes else "fictif"
        pieges = [
            fragment_piege(p, commune)
            for p in self.actifs
            if (depuis is None or p.date.isoformat() >= depuis)
            and (jusqu_a is None or p.date.isoformat() <= jusqu_a)
        ]
        return (pieges + fragments)[:k]
