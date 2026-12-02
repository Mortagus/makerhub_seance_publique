"""The agent: loop, 4 thin tools, checks, trace (ticket 08, ADR 0003).

Public surface: `Agent`, `Resultat`, `ErreurAgent`, the LLM seam
(`ClientLLM`, `ErreurClientLLM`) and the trace (`Trace`, `Etape`).
"""

from seance_publique.agent.agent import Agent, ErreurAgent, Resultat
from seance_publique.agent.client import ClientLLM, ErreurClientLLM
from seance_publique.agent.trace import Etape, Trace

__all__ = ["Agent", "ClientLLM", "ErreurAgent", "ErreurClientLLM", "Etape", "Resultat", "Trace"]
