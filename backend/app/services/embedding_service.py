# =============================================================================
# backend/app/services/embedding_service.py      — Phase 4: Embeddings
# =============================================================================
# Generates 384-dimensional vector embeddings using all-MiniLM-L6-v2.
#
# WHY THIS MODEL?
#   all-MiniLM-L6-v2 is a lightweight sentence transformer that:
#   - Produces 384-dimensional embeddings (small → fast pgvector search)
#   - Achieves ~80% of BERT-Large quality at 20% of its size
#   - Runs well on CPU (no GPU required for our load)
#   - Is specifically fine-tuned for semantic similarity tasks
#
# HOW EMBEDDINGS WORK:
#   The model encodes text into a point in 384-dimensional space.
#   Texts with similar MEANING cluster close together — even with
#   different wording. So we can match:
#     "IndexError: list index out of range"   (user error)
#   against a cached entry for:
#     "IndexError: list index 5 is out of range for list of length 3"
#   Both map to nearby vectors → high cosine similarity → cache hit.
#
# WHAT WE EMBED:
#   We concatenate code + error into ONE string before embedding.
#   This captures both structural context (code pattern) AND error type
#   in a single vector — better cache recall than embedding separately.
# =============================================================================

import logging
import hashlib

import numpy as np

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Manages the sentence-transformer model and generates vector embeddings.

    The model is loaded ONCE on first use and cached for the process lifetime.
    Subsequent calls reuse the same model instance — no repeated loading.
    """

    def __init__(self):
        self._model = None
        self._model_name: str = ""

    def _load_model(self) -> None:
        """
        Lazy-load the sentence-transformer model on first embed() call.

        WHY LAZY?
          1. sentence-transformers downloads the model (~90MB) on first import
          2. We don't want to block FastAPI startup — model loads on first request
          3. Docker health checks pass immediately; model loads in background
        """
        if self._model is not None:
            return

        from app.core.config import get_settings
        settings = get_settings()

        logger.info(f"⏳ Loading embedding model: {settings.embedding_model}")
        logger.info("   (First run downloads ~90MB — may take 30-60 seconds)")

        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(settings.embedding_model)
            self._model_name = settings.embedding_model
            logger.info(f"✅ Embedding model loaded: {settings.embedding_model}")
        except ImportError:
            raise RuntimeError(
                "sentence-transformers not installed. "
                "Run: pip install sentence-transformers"
            )
        except Exception as exc:
            # Network / HF hub errors or other runtime failures can occur
            # while downloading model files. Surface a clear error so callers
            # can handle AI-unavailable scenarios instead of crashing.
            logger.exception("Failed to load embedding model")
            raise RuntimeError(f"Failed to load embedding model: {exc}")

    def embed_text(self, text: str) -> list[float]:
        """
        Generate a 384-dimensional embedding for any text string.

        Args:
            text: Input text to embed.

        Returns:
            List of 384 floats representing the semantic embedding.
        """
        self._load_model()

        normalized = text.strip()

        embedding = self._model.encode(
            normalized,
            normalize_embeddings=True,   # L2-normalize → cosine = dot product
            show_progress_bar=False,
        )

        return embedding.tolist()

    def embed_code_error(self, code: str, error_text: str) -> list[float]:
        """
        Generate an embedding for the combined code + error context.

        CONCATENATION STRATEGY:
        We use a structured template with a clear separator so the model
        distinguishes code from error text consistently across all entries.

        Args:
            code:       The buggy source code.
            error_text: The exception/error message.

        Returns:
            384-dimensional embedding vector.
        """
        # Truncate very long code — all-MiniLM-L6-v2 has a 256-token limit.
        # We take the TAIL of the code (more likely to contain the buggy line).
        code_truncated = code[-2000:] if len(code) > 2000 else code

        combined = (
            f"CODE:\n{code_truncated}\n\n"
            f"### ERROR ###\n{error_text}"
        )

        return self.embed_text(combined)

    def compute_fingerprint(self, code: str, error_text: str) -> str:
        """
        SHA-256 fingerprint for exact (byte-for-byte) deduplication.

        Used as a fast pre-check: if two errors are IDENTICAL, skip
        embedding computation and return the cached solution immediately.

        Returns:
            16-char hex string (first 16 chars of SHA-256 hash).
        """
        content = f"{code.strip()}|{error_text.strip()}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]


# Module-level singleton — model stays loaded in RAM
embedding_service = EmbeddingService()
