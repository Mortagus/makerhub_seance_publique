"""MCP server mounted at /mcp: JSON-RPC over HTTP, fictitious points, no index."""

from __future__ import annotations

import json

import pytest
from agent_fictif import CLASSE_AUTRE, ECOLE_SUBSIDE, GARDERIES
from test_api import _client

from seance_publique.agent.outils import MAX_CARACTERES_REQUETE

EN_TETES = {"Accept": "application/json, text/event-stream"}


@pytest.fixture
def mcp():
    client, _, journal, _ = _client()
    with client:  # runs the lifespan, and with it the MCP session manager
        recherche = client.app.state.services.recherche

        def rpc(methode, params, hote="127.0.0.1:8000"):
            reponse = client.post(
                "/mcp",
                headers={**EN_TETES, "Host": hote},
                json={"jsonrpc": "2.0", "id": 1, "method": methode, "params": params},
            )
            return reponse

        yield rpc, recherche, journal


def _appeler(rpc, **arguments):
    reponse = rpc("tools/call", {"name": "search_passages", "arguments": arguments})
    assert reponse.status_code == 200
    resultat = reponse.json()["result"]
    texte = resultat["content"][0]["text"]
    return resultat.get("isError", False), texte


def test_un_seul_outil_en_lecture_seule_qui_liste_les_communes(mcp):
    rpc, _, _ = mcp
    outils = rpc("tools/list", {}).json()["result"]["tools"]
    assert [o["name"] for o in outils] == ["search_passages"]
    outil = outils[0]
    assert outil["annotations"]["readOnlyHint"] is True
    schema = outil["inputSchema"]
    assert schema["required"] == ["query", "commune"]
    assert schema["properties"]["query"]["maxLength"] == MAX_CARACTERES_REQUETE
    assert "fictiville (Fictiville" in schema["properties"]["commune"]["description"]
    assert "autreville (Autreville" in schema["properties"]["commune"]["description"]


def test_recherche_filtree_sur_la_commune_avec_le_lien_officiel(mcp):
    rpc, recherche, journal = mcp
    erreur, texte = _appeler(rpc, query="écoles communales", commune="fictiville")
    assert not erreur
    passages = json.loads(texte)
    assert [p["point_id"] for p in passages][:2] == [ECOLE_SUBSIDE.id, GARDERIES.id]
    assert CLASSE_AUTRE.id not in [p["point_id"] for p in passages]
    premier = passages[0]
    assert premier["url"] == ECOLE_SUBSIDE.url
    assert premier["commune"] == "fictiville"
    assert premier["texte"].startswith("Le conseil octroie un subside")
    assert recherche.appels[-1]["communes"] == ["fictiville"]
    assert recherche.appels[-1]["k"] == 8
    assert journal.depense_usd == 0  # no LLM, no cost


def test_dates_transmises_a_la_recherche(mcp):
    rpc, recherche, _ = mcp
    erreur, _ = _appeler(
        rpc, query="écoles", commune="fictiville", date_from="2020-01-01", date_to="2025-12-31"
    )
    assert not erreur
    assert recherche.appels[-1]["depuis"] == "2020-01-01"
    assert recherche.appels[-1]["jusqu_a"] == "2025-12-31"


@pytest.mark.parametrize(
    ("arguments", "attendu"),
    [
        ({"query": "écoles", "commune": "liege"}, "unknown commune 'liege'"),
        ({"query": "écoles"}, "commune"),
        ({"query": "", "commune": "fictiville"}, "query"),
        ({"query": "x" * (MAX_CARACTERES_REQUETE + 1), "commune": "fictiville"}, "query"),
        (
            {"query": "écoles", "commune": "fictiville", "date_from": "2099-01-01"},
            "invalid arguments",
        ),
        (
            {
                "query": "écoles",
                "commune": "fictiville",
                "date_from": "2025-02-01",
                "date_to": "2025-01-01",
            },
            "date_from is after date_to",
        ),
    ],
)
def test_arguments_refuses_sans_recherche(mcp, arguments, attendu):
    rpc, recherche, _ = mcp
    erreur, texte = _appeler(rpc, **arguments)
    assert erreur
    assert attendu in texte
    assert recherche.appels == []


def test_commune_inconnue_liste_les_communes_couvertes(mcp):
    rpc, _, _ = mcp
    _, texte = _appeler(rpc, query="écoles", commune="liege")
    assert "fictiville" in texte and "autreville" in texte


def test_hote_etranger_refuse(mcp):
    # DNS rebinding protection: a web page cannot reach the local server
    # through a domain name that points to 127.0.0.1.
    rpc, _, _ = mcp
    assert rpc("tools/list", {}, hote="evil.example").status_code == 421
