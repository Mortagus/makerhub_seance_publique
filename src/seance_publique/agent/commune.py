"""Commune of the question, chosen by the code, never by the LLM (§5 bis).

Deterministic, free, and out of reach of an injection: the names of the
covered communes are looked for as whole words in the question, without
case or accents. Villages and former communes are not recognised (known
limit: one more click).
"""

from __future__ import annotations

import re

from seance_publique.corpus import Couverture
from seance_publique.recherche.expansion import sans_accents


def detecter_communes(question: str, couverture: Couverture) -> list[str]:
    """Slugs of the covered communes named in the question, in register order."""
    cle = sans_accents(question)
    return [
        c.commune
        for c in couverture.communes
        if re.search(rf"\b{re.escape(sans_accents(c.nom))}\b", cle)
    ]
