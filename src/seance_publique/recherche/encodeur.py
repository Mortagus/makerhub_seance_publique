"""Text -> vector. The real encoder is Qwen3-Embedding-0.6B, local, float32.

The `Encodeur` protocol is the seam for tests: they use a tiny deterministic
encoder and never download the model weights (~1.2 GB).
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

import numpy as np
from numpy.typing import NDArray

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

MODELE_EMBEDDINGS = "Qwen/Qwen3-Embedding-0.6B"


class Encodeur(Protocol):
    @property
    def nom(self) -> str: ...

    def encoder_documents(self, textes: list[str]) -> NDArray[np.float32]:
        """One normalised row per text."""
        ...

    def encoder_requete(self, texte: str) -> NDArray[np.float32]:
        """One normalised vector."""
        ...


class EncodeurQwen:
    """Loads the model on first use; `cuda` when available, else the CPU."""

    MAX_TOKENS = 1024  # as in the prototype; ~300 words of French is far below
    TAILLE_LOT = 16

    def __init__(self, appareil: str | None = None):
        self._appareil = appareil
        self._modele: SentenceTransformer | None = None

    @property
    def nom(self) -> str:
        return MODELE_EMBEDDINGS

    @property
    def appareil(self) -> str:
        return str(self._charger().device)

    def _charger(self) -> SentenceTransformer:
        if self._modele is None:
            import torch
            from sentence_transformers import SentenceTransformer

            # float32 on both sides (design decision): the published weights
            # are bfloat16, which sentence-transformers would keep by default,
            # and bfloat16 is emulated, very slowly, on most CPUs.
            self._modele = SentenceTransformer(
                MODELE_EMBEDDINGS,
                device=self._appareil,
                model_kwargs={"dtype": torch.float32},
            )
            self._modele.max_seq_length = self.MAX_TOKENS
        return self._modele

    def encoder_documents(self, textes: list[str]) -> NDArray[np.float32]:
        vecteurs = self._charger().encode(
            textes, batch_size=self.TAILLE_LOT, normalize_embeddings=True, show_progress_bar=False
        )
        return np.asarray(vecteurs, dtype=np.float32)

    def encoder_requete(self, texte: str) -> NDArray[np.float32]:
        # Qwen3 embeds queries with an instruction prompt, documents without.
        vecteur = self._charger().encode(texte, prompt_name="query", normalize_embeddings=True)
        return np.asarray(vecteur, dtype=np.float32)
