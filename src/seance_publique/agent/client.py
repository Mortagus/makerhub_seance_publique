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
    """A tool as the LLM sees it: its name, what it does, its arguments."""

    nom: str
    description: str  # read by the LLM to decide when to call the tool
    schema: dict[str, object]  # JSON schema of the arguments


@dataclass(frozen=True)
class AppelOutil:
    """A tool call asked by the LLM; the arguments are not validated yet."""

    id: str  # given by the provider; the result must carry it back (`ResultatOutil`)
    nom: str
    arguments: dict[str, object]  # as written by the LLM, validated by `Outils`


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
    """A user message written by the code: the question, or an instruction to
    rephrase or correct the final answer. Never the raw text of the citizen alone.
    """

    texte: str


@dataclass(frozen=True)
class ResultatOutil:
    """The result of one tool call, sent back to the LLM."""

    appel_id: str  # id of the `AppelOutil` it answers
    contenu: str  # JSON (see `outils.ResultatExecution`)
    erreur: bool = False  # True: `contenu` holds an error the LLM can react to


@dataclass(frozen=True)
class ResultatsOutils:
    """All the results of one turn, in a single user message."""

    resultats: list[ResultatOutil]


Message = MessageUtilisateur | ReponseClient | ResultatsOutils


@dataclass(frozen=True)
class RequeteLLM:
    """Everything one LLM call needs; the adapter translates it to the API."""

    systeme: str
    messages: list[Message]
    outils: list[DefinitionOutil]  # always sent: the history may hold tool calls
    outils_permis: bool  # False: the adapter sends tool_choice "none"
    format_reponse: dict[str, object]  # JSON schema of the final answer
    max_tokens: int


class ErreurClientLLM(Exception):
    """The provider could not answer (network, 5xx, rate limit after retries)."""


class ConfigurationInvalide(ErreurClientLLM):
    """The provider rejects our request or our credentials (bad schema or
    parameter, invalid key, no access, unknown model): retrying cannot help,
    the configuration or the code must be fixed.
    """


class LimiteFournisseurAtteinte(ErreurClientLLM):
    """The spending limit set at the provider (Anthropic Console) is reached.

    Not a temporary failure: the agent reports it as `plafond_atteint`, like
    its own cap, instead of `llm_indisponible`.
    """


class ClientLLM(Protocol):
    """The contract of an LLM client (structural: no need to inherit from it)."""

    def creer(self, requete: RequeteLLM) -> ReponseClient:
        """Send one request and return the assistant's turn.

        Raises:
            ErreurClientLLM: the provider could not answer.
        """
        ...
