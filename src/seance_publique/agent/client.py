"""The seam between the agent and the LLM.

The agent only knows these small types; an adapter translates them to the
provider's API (Anthropic in E5), and `FauxClientLLM` replays a script in the
tests. Shapes follow the Messages API: a conversation of user messages,
assistant responses (text and tool calls) and tool results.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from seance_publique.couts import Usage


@dataclass(frozen=True)
class DefinitionOutil:
    nom: str
    description: str
    schema: dict[str, object]  # JSON schema of the arguments


@dataclass(frozen=True)
class AppelOutil:
    id: str
    nom: str
    arguments: dict[str, object]


@dataclass(frozen=True)
class ReponseClient:
    """One assistant turn."""

    texte: str  # text blocks joined; the JSON answer on the final turn
    appels_outils: list[AppelOutil]
    arret: str  # stop_reason: end_turn, tool_use, max_tokens, refusal…
    modele: str
    usage: Usage
    # The adapter's own content blocks, replayed unchanged on the next call
    # (thinking blocks must go back as they came). Never read by the agent.
    brut: object = field(default=None, compare=False, repr=False)


@dataclass(frozen=True)
class MessageUtilisateur:
    texte: str


@dataclass(frozen=True)
class ResultatOutil:
    appel_id: str
    contenu: str  # JSON
    erreur: bool = False


@dataclass(frozen=True)
class ResultatsOutils:
    """All the results of one turn, in a single user message."""

    resultats: list[ResultatOutil]


Message = MessageUtilisateur | ReponseClient | ResultatsOutils


@dataclass(frozen=True)
class RequeteLLM:
    systeme: str
    messages: list[Message]
    outils: list[DefinitionOutil]  # always sent: the history may hold tool calls
    outils_permis: bool  # False: the adapter sends tool_choice "none"
    format_reponse: dict[str, object]  # JSON schema of the final answer
    max_tokens: int


class ErreurClientLLM(Exception):
    """The provider could not answer (network, 5xx, rate limit after retries)."""


class ClientLLM(Protocol):
    def creer(self, requete: RequeteLLM) -> ReponseClient: ...
