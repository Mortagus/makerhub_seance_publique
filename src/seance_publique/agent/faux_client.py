"""Scripted LLM client: tests the whole agent without credit.

Each step of the script is a `ReponseClient`, or a function of the request
that returns one (to answer with what the tools returned, for instance).
Every request is kept in `requetes` for the assertions.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from typing import Any

from seance_publique.agent.client import AppelOutil, ReponseClient, RequeteLLM
from seance_publique.couts import Usage

Pas = ReponseClient | Callable[[RequeteLLM], ReponseClient]
MODELE_FAUX = "faux-modele"
USAGE_FAUX = Usage(entree=1000, sortie=200)


class ScriptEpuise(AssertionError):
    pass


class FauxClientLLM:
    def __init__(self, script: Iterable[Pas]):
        self._script = list(script)
        self.requetes: list[RequeteLLM] = []

    def creer(self, requete: RequeteLLM) -> ReponseClient:
        self.requetes.append(requete)
        if not self._script:
            raise ScriptEpuise(f"Appel n° {len(self.requetes)} non prévu par le script.")
        pas = self._script.pop(0)
        return pas(requete) if callable(pas) else pas


def reponse_finale(
    contenu: dict[str, Any] | str, usage: Usage = USAGE_FAUX, arret: str = "end_turn"
) -> ReponseClient:
    texte = contenu if isinstance(contenu, str) else json.dumps(contenu, ensure_ascii=False)
    return ReponseClient(
        texte=texte, appels_outils=[], arret=arret, modele=MODELE_FAUX, usage=usage
    )


def appels(*outils: tuple[str, dict[str, Any]], usage: Usage = USAGE_FAUX) -> ReponseClient:
    """One turn asking for these tools: `appels(("timeline", {"topic": "écoles"}))`."""
    return ReponseClient(
        texte="",
        appels_outils=[
            AppelOutil(id=f"appel-{i}", nom=nom, arguments=args)
            for i, (nom, args) in enumerate(outils)
        ],
        arret="tool_use",
        modele=MODELE_FAUX,
        usage=usage,
    )
