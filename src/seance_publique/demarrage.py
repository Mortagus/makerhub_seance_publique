"""Startup shared by the command line and the API: load once, build the agent.

`construire_services` reads the settings, loads the price table, the cost log,
the corpus, the index and the tables, warms the search up and wires the agent.
The command line keeps the agent only; the API also serves the corpus
(Vérifier) and the coverage register, and the MCP server the search.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

from seance_publique.reglages import CHEMIN_TARIFS, Reglages

if TYPE_CHECKING:
    from seance_publique.agent import Agent, ClientLLM
    from seance_publique.agent.outils import Rechercheur
    from seance_publique.corpus import Corpus, Couverture
    from seance_publique.recherche import Recherche


@dataclass(frozen=True)
class Services:
    """What a running application holds: one agent, the corpus, the register and the search."""

    agent: Agent
    corpus: Corpus
    couverture: Couverture
    recherche: Rechercheur  # shared with the agent; the MCP server calls it directly


def construire_services(
    reglages: Reglages,
    client: ClientLLM | None = None,
    *,
    horloge: Callable[[], dt.datetime] | None = None,
    envelopper: Callable[[Recherche], Rechercheur] | None = None,
) -> Services:
    """Load everything the agent needs from the settings (corpus, index, tables).

    Args:
        reglages: settings (model, cap, data directory, API key).
        client: LLM client; the Anthropic adapter when omitted.
        horloge: current time; the real clock when omitted (fixed by `evaluer`).
        envelopper: wraps the search (`evaluer` adds the traps).

    Returns:
        The agent, ready to answer, with the corpus and the coverage register.

    Raises:
        TarifsInvalides, JournalInvalide, IndexIncompatible: the application
            cannot start (message for the user in the exception).
    """
    from seance_publique.agent import Agent
    from seance_publique.agent.client_anthropic import ClientAnthropic
    from seance_publique.corpus import calculer_couverture, charger_corpus, charger_non_couvert
    from seance_publique.couts import JournalCouts, charger_tarifs
    from seance_publique.orientation import charger_orientation
    from seance_publique.recherche import EncodeurQwen, Recherche

    data = reglages.data_dir
    tarifs = charger_tarifs(CHEMIN_TARIFS)
    journal = JournalCouts(data / "logs" / "couts.jsonl", reglages.plafond_depense_usd)
    corpus = charger_corpus(data / "processed")
    couverture = calculer_couverture(corpus, charger_non_couvert(data / "non_couvert.json"))
    recherche = Recherche(corpus, EncodeurQwen(), data / "index")
    recherche.prechauffer()  # load the model now, not during the first question
    agent = Agent(
        client=client or ClientAnthropic(reglages.modele, api_key=reglages.cle_api()),
        corpus=corpus,
        couverture=couverture,
        recherche=envelopper(recherche) if envelopper else recherche,
        orientation=charger_orientation(data / "orientation.json"),
        journal=journal,
        tarifs=tarifs,
        modele=reglages.modele,
        horloge=horloge,
    )
    # The MCP server gets the plain search: the traps of `evaluer` are for the agent only.
    return Services(agent=agent, corpus=corpus, couverture=couverture, recherche=recherche)
