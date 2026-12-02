"""Orientation table `data/orientation.json`: which level of government
usually handles a subject (agent tools ticket, decision 6).

Written by hand with a source per line, versioned; the LLM picks a line by
its `id` (`Refus.orientation_id`) and the code builds the message from it.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

Niveau = Literal["commune", "province", "région", "communauté", "fédéral"]


class LigneOrientation(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(min_length=1)
    sujet: str
    exemples: list[str]
    niveau: Niveau
    organisme: str
    source_url: str
    consulte_le: dt.date


def charger_orientation(chemin: Path) -> list[LigneOrientation]:
    lignes = TypeAdapter(list[LigneOrientation]).validate_python(
        json.loads(chemin.read_text(encoding="utf-8"))
    )
    ids = [ligne.id for ligne in lignes]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Identifiants en double dans {chemin}.")
    return lignes
