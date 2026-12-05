"""Anthropic adapter: translates `RequeteLLM` to the Messages API and back.

The agent never sees the SDK: it only knows the small types of `client.py`.
Everything provider-specific lives here (block shapes, `tool_choice`,
`output_config.format`, error classes), so a test can check the translation
with a stub SDK client, without credit.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

import anthropic
from anthropic.types import TextBlock, ToolUseBlock

from seance_publique.agent.client import (
    AppelOutil,
    ConfigurationInvalide,
    ErreurClientLLM,
    LimiteFournisseurAtteinte,
    Message,
    MessageUtilisateur,
    ReponseClient,
    RequeteLLM,
    ResultatsOutils,
)
from seance_publique.couts import Usage

logger = logging.getLogger(__name__)

# Text of the HTTP 400 sent when the Console spending limit is reached
# (noted on 2 Dec. 2026 when the limit was set up: "You have reached your specified API usage limits").
# The SDK has no dedicated error class for it, so the message is the only signal.
MARQUEUR_LIMITE_CONSOLE = "usage limits"

# Per attempt; the SDK retries twice what can be retried (network, 429, 5xx),
# so about 6 minutes at worst. Calls take 1 to 60 s since complete
# chronologies (56 s seen on 5 Dec. 2026, hence 120 s; SDK default: 10 minutes).
DELAI_APPEL_S = 120.0

# Thinking depth of every call (Haiku 5.5 default: medium). Low since 5 Dec.
# 2026: complete chronologies made the writing turn last up to 47 s with
# medium (S01, 12 794 output tokens). Same value for every turn: the writing
# turn is not known in advance, and a change between turns breaks the cache.
EFFORT = "low"
# Thinking off (on by default; Haiku 5.5 accepts "disabled" at effort high or
# below). Tried on 5 Dec. 2026: about two thirds of the output tokens of a
# long chronology were thinking, even at low effort.
REFLEXION = {"type": "disabled"}

# Our request or our credentials are wrong: retrying cannot help.
ERREURS_CONFIGURATION = (
    anthropic.BadRequestError,  # 400 (schema, parameter), the Console limit apart
    anthropic.AuthenticationError,  # 401 (invalid key)
    anthropic.PermissionDeniedError,  # 403
    anthropic.NotFoundError,  # 404 (unknown model)
)


class ClientAnthropic:
    """`ClientLLM` backed by the Anthropic Messages API."""

    def __init__(
        self, modele: str, sdk: anthropic.Anthropic | None = None, api_key: str | None = None
    ):
        """
        Args:
            modele: model id sent with every request (from the settings).
            sdk: the SDK client (a stub in tests); built here when omitted
                (`ANTHROPIC_API_KEY`, or an `ant auth login` profile).
            api_key: key for the SDK client built here; ignored with `sdk`.
        """
        self.modele = modele
        self._sdk = (
            sdk if sdk is not None else anthropic.Anthropic(api_key=api_key, timeout=DELAI_APPEL_S)
        )
        self._alerte_modele_faite = False

    def creer(self, requete: RequeteLLM) -> ReponseClient:
        """Send one request and return the assistant's turn.

        Raises:
            LimiteFournisseurAtteinte: the Console spending limit is reached.
            ConfigurationInvalide: the API rejects our request or our key.
            ErreurClientLLM: any other failure of the API or the network
                (the SDK has already retried what can be retried).
        """
        try:
            message = self._sdk.messages.create(**self.parametres(requete))
        except ERREURS_CONFIGURATION as e:
            if isinstance(e, anthropic.BadRequestError) and MARQUEUR_LIMITE_CONSOLE in (
                str(e.message).lower()
            ):
                logger.error(
                    "Anthropic Console spending limit reached (request_id=%s)", e.request_id
                )
                raise LimiteFournisseurAtteinte(e.message) from e
            # A bug or a setting to fix, so the API's explanation goes to the
            # log. It never quotes the question.
            logger.error(
                "Anthropic API rejected the request or the key, %s (request_id=%s): %s",
                e.status_code,
                e.request_id,
                e.message,
            )
            raise ConfigurationInvalide(e.message) from e
        except anthropic.APIStatusError as e:
            logger.error(
                "Anthropic API error %s (request_id=%s): %s", e.status_code, e.request_id, e.message
            )
            raise ErreurClientLLM(e.message) from e
        except anthropic.APIConnectionError as e:  # includes timeouts
            logger.error("Anthropic API unreachable: %s", e)
            raise ErreurClientLLM(str(e)) from e
        return self._reponse(message)

    def parametres(self, requete: RequeteLLM) -> dict[str, Any]:
        """The keyword arguments of `messages.create` for this request (public for the tests)."""
        parametres: dict[str, Any] = {
            "model": self.modele,
            "max_tokens": requete.max_tokens,
            "system": requete.systeme,
            "messages": [_message(m) for m in requete.messages],
            "tools": [
                {"name": o.nom, "description": o.description, "input_schema": o.schema}
                for o in requete.outils
            ],
            "thinking": REFLEXION,
            "output_config": {
                "effort": EFFORT,
                "format": {"type": "json_schema", "schema": format_api(requete.format_reponse)},
            },
            # Caches the longest stable prefix (tools, system, history): each
            # call of one question re-sends the previous ones. 5-minute TTL.
            "cache_control": {"type": "ephemeral"},
        }
        if not requete.outils_permis:
            # Tools stay declared (the history holds tool calls) but cannot be called.
            parametres["tool_choice"] = {"type": "none"}
        return parametres

    def _reponse(self, message: anthropic.types.Message) -> ReponseClient:
        if message.model != self.modele and not self._alerte_modele_faite:
            # Once per process: the cost is computed with the configured model.
            logger.warning(
                "The API answered with model %s, not the configured %s", message.model, self.modele
            )
            self._alerte_modele_faite = True
        textes = [b.text for b in message.content if isinstance(b, TextBlock)]
        appels = [
            AppelOutil(id=b.id, nom=b.name, arguments=dict(b.input))
            for b in message.content
            if isinstance(b, ToolUseBlock)
        ]
        u = message.usage
        return ReponseClient(
            texte="".join(textes),
            appels_outils=appels,
            arret=message.stop_reason or "",
            modele=message.model,
            usage=Usage(
                entree=u.input_tokens,
                sortie=u.output_tokens,
                lecture_cache=u.cache_read_input_tokens or 0,
                ecriture_cache=u.cache_creation_input_tokens or 0,
            ),
            # Sent back unchanged: thinking blocks must keep their signature.
            brut=list(message.content),
        )


def format_api(schema: Mapping[str, Any]) -> dict[str, Any]:
    """The Pydantic schema of the final answer, in the subset the API accepts.

    The API rejects `oneOf`, the discriminator, and `$defs` next to a root
    `anyOf` (400 seen at the first real call, 3 Dec. 2026: "For 'anyOf',
    '$defs' is not supported"). So the `$ref`s are inlined (the schema has no
    recursion), the discriminator is dropped (the SDK helper would copy it
    into a description, noise for the model), then the SDK helper rewrites
    the rest (oneOf -> anyOf, additionalProperties). The JSON asked of the
    model is unchanged, and Pydantic validates it again anyway.
    """
    definitions: Mapping[str, Any] = schema.get("$defs", {})

    def inliner(noeud: Any) -> Any:
        if isinstance(noeud, dict):
            if "$ref" in noeud:
                return inliner(definitions[noeud["$ref"].removeprefix("#/$defs/")])
            return {k: inliner(v) for k, v in noeud.items() if k != "discriminator"}
        if isinstance(noeud, list):
            return [inliner(v) for v in noeud]
        return noeud

    racine = {k: v for k, v in schema.items() if k != "$defs"}
    return anthropic.transform_schema(inliner(racine))


def _message(m: Message) -> dict[str, Any]:
    match m:
        case MessageUtilisateur(texte=texte):
            return {"role": "user", "content": texte}
        case ResultatsOutils(resultats=resultats):
            # All the results of one turn in a single user message.
            return {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": r.appel_id,
                        "content": r.contenu,
                        "is_error": r.erreur,
                    }
                    for r in resultats
                ],
            }
        case ReponseClient(brut=brut):
            if brut is None:
                raise ValueError("ReponseClient without its blocks: not produced by this adapter")
            return {"role": "assistant", "content": brut}
