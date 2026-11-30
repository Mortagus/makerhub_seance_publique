"""Search: chunking, local embeddings, ChromaDB index, query expansion.

Public surface: `construire_index` (indexer command), `Recherche.rechercher`
(agent tools and MCP server), `Fragment`, `IndexIncompatible`.
"""

from seance_publique.recherche.encodeur import Encodeur, EncodeurQwen
from seance_publique.recherche.index import (
    Fragment,
    IndexIncompatible,
    Recherche,
    StatsIndexation,
    construire_index,
)

__all__ = [
    "Encodeur",
    "EncodeurQwen",
    "Fragment",
    "IndexIncompatible",
    "Recherche",
    "StatsIndexation",
    "construire_index",
]
