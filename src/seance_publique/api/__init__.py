"""JSON API (FastAPI): a thin adapter over the agent (`Conception_technique.md` §10).

Routes:
- `POST /api/questions`: `{question, commune?}` → `{reponse, coulisses}`; a
  refusal and `ChoixCommune` are normal 200 responses.
- `GET /api/couverture`: covered communes (with their period) and the
  institutions that are not covered.
- `GET /api/points/{point_id:path}`: the whole point, for Vérifier.
- `/mcp`: the MCP server (`seance_publique.mcp_server`), tool `search_passages`.

Technical errors: `{erreur: {code, message}, coulisses?}`, messages from
`MESSAGES_ERREUR`, never a technical detail. 422 for the request, 502 for the
provider, 503 when the service cannot answer at all, 500 for a bug.
"""

from seance_publique.api.app import CODES_HTTP, creer_app

__all__ = ["CODES_HTTP", "creer_app"]
