"""The Anthropic adapter, against a stub SDK client: no network, no credit."""

from __future__ import annotations

import logging

import anthropic
import httpx2
import pytest

from seance_publique.agent.client import (
    ConfigurationInvalide,
    DefinitionOutil,
    ErreurClientLLM,
    LimiteFournisseurAtteinte,
    MessageUtilisateur,
    RequeteLLM,
    ResultatOutil,
    ResultatsOutils,
)
from seance_publique.agent.client_anthropic import DELAI_APPEL_S, ClientAnthropic
from seance_publique.reponses import schema_reponse_llm

MODELE = "claude-haiku-5-5"
OUTIL = DefinitionOutil(
    nom="coverage",
    description="What is covered.",
    schema={"type": "object", "properties": {}, "additionalProperties": False},
)


def _message(*blocs: dict, model: str = MODELE, stop_reason: str = "end_turn", **usage):
    return anthropic.types.Message.model_validate(
        {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": model,
            "content": list(blocs),
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 100, "output_tokens": 20, **usage},
        }
    )


class _Messages:
    def __init__(self, reponses):
        self.reponses = list(reponses)
        self.appels: list[dict] = []

    def create(self, **parametres):
        self.appels.append(parametres)
        reponse = self.reponses.pop(0)
        if isinstance(reponse, Exception):
            raise reponse
        return reponse


class _SDK:
    def __init__(self, *reponses):
        self.messages = _Messages(reponses)


def _requete(*messages, outils_permis: bool = True) -> RequeteLLM:
    return RequeteLLM(
        systeme="System prompt.",
        messages=list(messages) or [MessageUtilisateur("<question>Q</question>")],
        outils=[OUTIL],
        outils_permis=outils_permis,
        format_reponse=schema_reponse_llm(),
        max_tokens=16_000,
    )


def _erreur(classe, status: int, message: str):
    requete = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    reponse = httpx2.Response(status, request=requete)
    return classe(message, response=reponse, body={"error": {"message": message}})


# --- Request ---


def test_request_carries_model_system_tools_and_final_format():
    sdk = _SDK(_message({"type": "text", "text": "{}"}))
    ClientAnthropic(MODELE, sdk=sdk).creer(_requete())
    p = sdk.messages.appels[0]
    assert p["model"] == MODELE and p["max_tokens"] == 16_000 and p["system"] == "System prompt."
    assert p["tools"] == [
        {"name": "coverage", "description": "What is covered.", "input_schema": OUTIL.schema}
    ]
    assert "tool_choice" not in p  # auto: the model may call tools
    schema = p["output_config"]["format"]["schema"]
    assert p["output_config"]["format"]["type"] == "json_schema"
    assert p["output_config"]["effort"] == "low"
    # The API subset: anyOf instead of oneOf, no discriminator anywhere.
    assert len(schema["anyOf"]) == 4 and "oneOf" not in schema
    assert "discriminator" not in str(schema)
    # No $defs/$ref: rejected next to a root anyOf (400 at the first real call).
    assert "$defs" not in str(schema) and "$ref" not in str(schema)
    refus = next(v for v in schema["anyOf"] if v["properties"]["type"].get("const") == "refus")
    assert refus["additionalProperties"] is False and "motif" in refus["required"]
    source = schema["anyOf"][0]["properties"]["affirmations"]["items"]["properties"]["sources"]
    assert source["items"]["required"] == ["point_id", "passage"]


def test_tools_forbidden_means_tool_choice_none_with_tools_still_declared():
    sdk = _SDK(_message({"type": "text", "text": "{}"}))
    ClientAnthropic(MODELE, sdk=sdk).creer(_requete(outils_permis=False))
    p = sdk.messages.appels[0]
    assert p["tool_choice"] == {"type": "none"} and len(p["tools"]) == 1


def test_request_without_tools_sends_no_tool_parameter():
    # The LLM judge of the evaluation declares no tool.
    sdk = _SDK(_message({"type": "text", "text": "{}"}))
    requete = _requete(outils_permis=False)
    sans_outils = RequeteLLM(
        systeme=requete.systeme,
        messages=requete.messages,
        outils=[],
        outils_permis=False,
        format_reponse=requete.format_reponse,
        max_tokens=requete.max_tokens,
    )
    ClientAnthropic(MODELE, sdk=sdk).creer(sans_outils)
    p = sdk.messages.appels[0]
    assert "tools" not in p and "tool_choice" not in p


def test_history_replays_assistant_blocks_and_groups_tool_results():
    premier = _message(
        {"type": "thinking", "thinking": "", "signature": "sig"},
        {"type": "tool_use", "id": "toolu_1", "name": "coverage", "input": {}},
        stop_reason="tool_use",
    )
    sdk = _SDK(premier, _message({"type": "text", "text": "{}"}))
    client = ClientAnthropic(MODELE, sdk=sdk)
    question = MessageUtilisateur("<question>Q</question>")
    tour = client.creer(_requete(question))
    resultats = ResultatsOutils(
        [ResultatOutil("toolu_1", '{"ok": true}'), ResultatOutil("toolu_2", "bad", erreur=True)]
    )
    client.creer(_requete(question, tour, resultats))

    messages = sdk.messages.appels[1]["messages"]
    assert messages[0] == {"role": "user", "content": "<question>Q</question>"}
    # The thinking block goes back unchanged, signature included.
    assert messages[1]["role"] == "assistant"
    assert [b.type for b in messages[1]["content"]] == ["thinking", "tool_use"]
    assert messages[1]["content"][0].signature == "sig"
    assert messages[2] == {
        "role": "user",
        "content": [
            {
                "type": "tool_result",
                "tool_use_id": "toolu_1",
                "content": '{"ok": true}',
                "is_error": False,
            },
            {"type": "tool_result", "tool_use_id": "toolu_2", "content": "bad", "is_error": True},
        ],
    }


# --- Response ---


def test_response_text_tool_calls_stop_reason_and_usage():
    sdk = _SDK(
        _message(
            {"type": "text", "text": "Je cherche."},
            {"type": "tool_use", "id": "toolu_1", "name": "timeline", "input": {"topic": "écoles"}},
            stop_reason="tool_use",
            cache_read_input_tokens=50,
            cache_creation_input_tokens=None,
        )
    )
    r = ClientAnthropic(MODELE, sdk=sdk).creer(_requete())
    assert r.texte == "Je cherche." and r.arret == "tool_use" and r.modele == MODELE
    assert [(a.id, a.nom, a.arguments) for a in r.appels_outils] == [
        ("toolu_1", "timeline", {"topic": "écoles"})
    ]
    assert (r.usage.entree, r.usage.sortie, r.usage.lecture_cache, r.usage.ecriture_cache) == (
        100,
        20,
        50,
        0,
    )


def test_other_model_in_the_response_is_logged_once(caplog):
    sdk = _SDK(*(_message({"type": "text", "text": "{}"}, model="claude-autre") for _ in range(2)))
    client = ClientAnthropic(MODELE, sdk=sdk)
    with caplog.at_level(logging.WARNING):
        client.creer(_requete())
        client.creer(_requete())
    alertes = [r for r in caplog.records if "claude-autre" in r.getMessage()]
    assert len(alertes) == 1


# --- Errors ---


def test_console_spending_limit_becomes_the_provider_limit_error():
    erreur = _erreur(
        anthropic.BadRequestError, 400, "You have reached your specified API usage limits."
    )
    with pytest.raises(LimiteFournisseurAtteinte):
        ClientAnthropic(MODELE, sdk=_SDK(erreur)).creer(_requete())


@pytest.mark.parametrize(
    "erreur",
    [
        _erreur(anthropic.BadRequestError, 400, "output_config.format: schema not supported"),
        _erreur(anthropic.AuthenticationError, 401, "Invalid bearer token"),
        _erreur(anthropic.PermissionDeniedError, 403, "Forbidden"),
        _erreur(anthropic.NotFoundError, 404, "model: claude-inconnu"),
    ],
    ids=["bad_request", "invalid_key", "forbidden", "unknown_model"],
)
def test_request_or_key_rejected_is_a_configuration_error(erreur):
    with pytest.raises(ConfigurationInvalide):
        ClientAnthropic(MODELE, sdk=_SDK(erreur)).creer(_requete())


@pytest.mark.parametrize(
    "erreur",
    [
        _erreur(anthropic.InternalServerError, 500, "Internal error"),
        _erreur(anthropic.RateLimitError, 429, "Rate limited"),
        anthropic.APIConnectionError(
            request=httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
        ),
    ],
    ids=["server", "rate_limit", "network"],
)
def test_temporary_failures_are_plain_provider_errors(erreur):
    with pytest.raises(ErreurClientLLM) as e:
        ClientAnthropic(MODELE, sdk=_SDK(erreur)).creer(_requete())
    assert type(e.value) is ErreurClientLLM


def test_sdk_client_built_here_has_a_short_timeout():
    client = ClientAnthropic(MODELE, api_key="sk-test")
    assert client._sdk.timeout == DELAI_APPEL_S == 120.0
