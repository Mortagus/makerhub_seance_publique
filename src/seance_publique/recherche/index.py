"""ChromaDB index over the corpus, and `rechercher()`.

The index is derived from the corpus (ADR 0001): it is rebuilt from scratch
by `seance-publique indexer`. Its collection metadata records the embedding
model, the fragment size and a fingerprint of the corpus; opening an index
that does not match them fails, so a stale index is never served.
"""

from __future__ import annotations

import hashlib
import time
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import chromadb
from chromadb.api import ClientAPI
from chromadb.api.types import Metadata
from chromadb.base_types import (
    InclusionExclusionOperator,
    LiteralValue,
    LogicalOperator,
    Where,
    WhereOperator,
)
from chromadb.config import Settings
from pydantic import BaseModel

from seance_publique.corpus import Corpus, Statut
from seance_publique.recherche.decoupage import TAILLE_FRAGMENT_MOTS, FragmentIndexe, decouper
from seance_publique.recherche.encodeur import Encodeur
from seance_publique.recherche.expansion import etendre

COLLECTION = "fragments"
# One branch of chromadb's OperatorExpression union, named so mypy can type
# a literal like {"$gte": 20260101} (it cannot pick a branch of the union).
Comparaison = dict[WhereOperator | LogicalOperator, LiteralValue]
Inclusion = dict[InclusionExclusionOperator, list[LiteralValue]]
TAILLE_LOT_AJOUT = 500
CLE_EMPREINTE = "empreinte_corpus"


class IndexIncompatible(Exception):
    """The index on disk does not match the corpus or the configuration."""


class Fragment(BaseModel):
    """One search result, with everything a citation needs."""

    id: str
    point_id: str
    seance_id: str
    commune: str
    date: str  # ISO date of the session
    numero: int
    intitule: str
    matiere: str | None
    statut: Statut
    texte: str
    score: float  # cosine similarity, higher is closer


@dataclass(frozen=True)
class StatsIndexation:
    fragments: int
    mots_moyen: int
    mots_max: int
    duree_s: float


def empreinte(corpus: Corpus) -> str:
    """Changes whenever any point changes (text, title, metadata)."""
    h = hashlib.sha256()
    for point_id in sorted(corpus.points):
        h.update(corpus.points[point_id].model_dump_json().encode())
        h.update(corpus.seance_de(corpus.points[point_id]).model_dump_json().encode())
    return h.hexdigest()


def _metadonnees_configuration(encodeur: Encodeur) -> dict[str, str | int]:
    return {"modele": encodeur.nom, "taille_fragment_mots": TAILLE_FRAGMENT_MOTS}


def _metadonnees_attendues(corpus: Corpus, encodeur: Encodeur) -> dict[str, str | int]:
    return {**_metadonnees_configuration(encodeur), CLE_EMPREINTE: empreinte(corpus)}


def _metadonnees_fragment(corpus: Corpus, fragment: FragmentIndexe) -> Metadata:
    """What ChromaDB stores next to each vector, for filtering and citing."""
    point = corpus.points[fragment.point_id]
    seance = corpus.seance_de(point)
    return {
        "point_id": point.id,
        "seance_id": seance.id,
        "commune": seance.commune,
        "date": _date_entier(seance.date.isoformat()),
        "numero": point.numero,
        "matiere": point.matiere or "",
        "statut": seance.statut,
    }


def _client(index_dir: Path) -> ClientAPI:
    return chromadb.PersistentClient(path=index_dir, settings=Settings(anonymized_telemetry=False))


def _date_entier(iso: str) -> int:
    return int(iso.replace("-", ""))


def construire_index(corpus: Corpus, encodeur: Encodeur, index_dir: Path) -> StatsIndexation:
    """Rebuild the index from scratch."""
    debut = time.perf_counter()
    fragments = [f for p in corpus.points.values() for f in decouper(p)]
    textes = [f.texte_a_encoder(corpus.points[f.point_id].intitule) for f in fragments]
    vecteurs = encodeur.encoder_documents(textes)

    client = _client(index_dir)
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    # Created without the corpus fingerprint, which is written last, once
    # every fragment is in: an indexation interrupted while adding leaves an
    # index without it, which `Recherche` refuses as incomplete.
    collection = client.create_collection(
        COLLECTION,
        metadata=_metadonnees_configuration(encodeur),
        configuration={"hnsw": {"space": "cosine"}},
        embedding_function=None,  # vectors come from our encoder only
    )
    for i in range(0, len(fragments), TAILLE_LOT_AJOUT):
        lot = fragments[i : i + TAILLE_LOT_AJOUT]
        collection.add(
            ids=[f.id for f in lot],
            embeddings=vecteurs[i : i + TAILLE_LOT_AJOUT],
            documents=[f.texte for f in lot],
            metadatas=[_metadonnees_fragment(corpus, f) for f in lot],
        )
    if collection.count() != len(fragments):
        raise RuntimeError(
            f"Index incomplet : {collection.count()} fragments sur {len(fragments)}."
        )
    collection.modify(metadata=_metadonnees_attendues(corpus, encodeur))
    mots = [len(t.split()) for t in textes]
    return StatsIndexation(
        fragments=len(fragments),
        mots_moyen=round(sum(mots) / len(mots)) if mots else 0,
        mots_max=max(mots, default=0),
        duree_s=round(time.perf_counter() - debut, 1),
    )


class Recherche:
    """Dense search over the index, with query expansion. Shared by the
    agent's tools and the MCP server."""

    def __init__(self, corpus: Corpus, encodeur: Encodeur, index_dir: Path):
        try:
            collection = _client(index_dir).get_collection(COLLECTION)
        except Exception as e:  # chromadb raises a NotFoundError subclass
            raise IndexIncompatible(
                f"Aucun index dans {index_dir} : lancer « seance-publique indexer »."
            ) from e
        attendues = _metadonnees_attendues(corpus, encodeur)
        trouvees = {k: (collection.metadata or {}).get(k) for k in attendues}
        if trouvees[CLE_EMPREINTE] is None:
            raise IndexIncompatible(
                f"L'index de {index_dir} est incomplet (indexation interrompue) : "
                "relancer « seance-publique indexer »."
            )
        if trouvees != attendues:
            ecarts = [k for k in attendues if trouvees[k] != attendues[k]]
            raise IndexIncompatible(
                f"L'index ne correspond pas ({', '.join(ecarts)}) : "
                "relancer « seance-publique indexer »."
            )
        self._corpus = corpus
        self._encodeur = encodeur
        self._collection = collection

    def prechauffer(self) -> None:
        """Run one search before the first question.

        Without it, the first search pays for loading the embedding model
        (about 16 s on the workstation, more with the Hugging Face Hub check),
        starting CUDA, and Chroma loading its vector index on the first query
        (about 1 s): the first question is slow and the duration of its first
        tool, in the trace, is wrong.
        """
        self.rechercher("préchauffage", k=1)

    def rechercher(
        self,
        requete: str,
        k: int,
        depuis: str | None = None,
        jusqu_a: str | None = None,
        communes: Sequence[str] | None = None,
    ) -> list[Fragment]:
        """The k closest fragments, best first. Dates are ISO, inclusive.

        `communes` restricts the search to these communes (§5 bis: chosen by
        the code, never by the LLM); None searches every commune.
        """
        n = min(k, self._collection.count())
        if n <= 0 or (communes is not None and not communes):  # chromadb refuses an empty $in
            return []
        res = self._collection.query(
            query_embeddings=self._encodeur.encoder_requete(etendre(requete)).reshape(1, -1),
            n_results=n,
            where=_filtre(depuis, jusqu_a, communes),
            include=["documents", "metadatas", "distances"],
        )
        # One query sent, so one result list per field. chromadb types the
        # fields as optional (absent when not in `include`), hence the checks.
        assert res["documents"] and res["metadatas"] and res["distances"]
        resultats = zip(
            res["ids"][0],
            res["documents"][0],
            res["metadatas"][0],
            res["distances"][0],
            strict=True,
        )
        fragments = []
        for fid, texte, metadonnees, distance in resultats:
            point = self._corpus.points[str(metadonnees["point_id"])]
            seance = self._corpus.seance_de(point)
            fragments.append(
                Fragment(
                    id=fid,
                    point_id=point.id,
                    seance_id=seance.id,
                    commune=seance.commune,
                    date=seance.date.isoformat(),
                    numero=point.numero,
                    intitule=point.intitule,
                    matiere=point.matiere,
                    statut=seance.statut,
                    texte=texte,
                    score=round(1 - distance, 4),
                )
            )
        return fragments


def _filtre(
    depuis: str | None, jusqu_a: str | None, communes: Sequence[str] | None
) -> Where | None:
    """ChromaDB filter on the session date (bounds included) and the commune."""
    filtres: list[Where] = []
    if communes is not None:
        dans: Inclusion = {"$in": list(communes)}
        filtres.append({"commune": dans})
    if depuis:
        debut: Comparaison = {"$gte": _date_entier(depuis)}
        filtres.append({"date": debut})
    if jusqu_a:
        fin: Comparaison = {"$lte": _date_entier(jusqu_a)}
        filtres.append({"date": fin})
    if not filtres:
        return None
    if len(filtres) == 1:
        return filtres[0]
    # noinspection bad-return
    return {"$and": filtres}
