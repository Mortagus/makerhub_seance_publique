"""Cost log `data/logs/couts.jsonl`: one JSON line per event, never any content.

E2 writes the `indexation` line (local embeddings: no API cost, duration
recorded). Question lines and the spending cap come with the agent (E4/E5).
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Literal

from pydantic import BaseModel


class LigneIndexation(BaseModel):
    horodatage: dt.datetime
    origine: Literal["indexation"] = "indexation"
    modele: str
    appareil: str
    fragments: int
    duree_s: float
    cout_usd: float = 0.0  # local model: no API call


def ajouter_au_journal(journal: Path, ligne: BaseModel) -> None:
    journal.parent.mkdir(parents=True, exist_ok=True)
    with journal.open("a", encoding="utf-8") as f:
        f.write(ligne.model_dump_json() + "\n")
