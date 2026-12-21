"""Step 1 FAQ semantic matcher using EmbeddingPort with deterministic lexical fallback."""

from __future__ import annotations

import threading
import time
from collections.abc import Sequence

from app.application.ports import EmbeddingPort
from app.domain.faq import (
    FAQ_ENTRIES,
    FaqEntry,
    cosine_similarity,
    is_faq_eligible_question,
    lexical_faq_match,
)

DEFAULT_FAQ_SIMILARITY_THRESHOLD = 0.78


class FaqMatcher:
    """Matches static bilingual FAQ entries via embeddings (cached) or lexical fallback."""

    def __init__(
        self,
        *,
        embedding_port: EmbeddingPort | None = None,
        entries: Sequence[FaqEntry] = FAQ_ENTRIES,
        similarity_threshold: float = DEFAULT_FAQ_SIMILARITY_THRESHOLD,
    ) -> None:
        self._embedding_port = embedding_port
        self._entries: tuple[FaqEntry, ...] = tuple(entries)
        self._threshold = float(similarity_threshold)
        self._lock = threading.Lock()
        self._anchor_pairs: list[tuple[FaqEntry, list[float]]] | None = None

    def _ensure_anchor_embeddings(
        self, *, timeout_seconds: float
    ) -> list[tuple[FaqEntry, list[float]]] | None:
        if self._embedding_port is None:
            return None
        cached = self._anchor_pairs
        if cached is not None:
            return cached

        sample_entries: list[FaqEntry] = []
        sample_texts: list[str] = []
        for entry in self._entries:
            for q in entry.sample_questions:
                sample_entries.append(entry)
                sample_texts.append(q)
        if not sample_texts:
            with self._lock:
                self._anchor_pairs = []
            return self._anchor_pairs

        # Compute outside lock so concurrent requests are not blocked during outbound HTTP calls
        vectors = self._embedding_port.embed(
            sample_texts,
            timeout_seconds=max(0.1, min(timeout_seconds, 8.0)),
        )
        if len(vectors) != len(sample_entries):
            return None
        pairs = list(zip(sample_entries, vectors))
        with self._lock:
            if self._anchor_pairs is None:
                self._anchor_pairs = pairs
            return self._anchor_pairs

    def match(
        self,
        question: str,
        *,
        remaining_seconds: float = 3.0,
    ) -> FaqEntry | None:
        if not is_faq_eligible_question(question):
            return None

        faq_deadline = time.monotonic() + max(0.0, float(remaining_seconds))

        if self._embedding_port is not None and (faq_deadline - time.monotonic()) > 0.2:
            try:
                anchor_budget = max(0.1, min((faq_deadline - time.monotonic()) * 0.65, 5.0))
                anchors = self._ensure_anchor_embeddings(timeout_seconds=anchor_budget)
                rem_after_anchor = faq_deadline - time.monotonic()
                if anchors and rem_after_anchor > 0.15:
                    query_vecs = self._embedding_port.embed(
                        [question.strip()],
                        timeout_seconds=max(0.1, min(rem_after_anchor, 3.0)),
                    )
                    if query_vecs:
                        q_vec = query_vecs[0]
                        best_entry: FaqEntry | None = None
                        best_score = -1.0
                        for entry, anchor_vec in anchors:
                            score = cosine_similarity(q_vec, anchor_vec)
                            if score > best_score:
                                best_score = score
                                best_entry = entry
                        if best_entry is not None and best_score >= self._threshold:
                            return best_entry
            except Exception:
                # Fall through cleanly to deterministic lexical FAQ matching
                pass

        return lexical_faq_match(question, self._entries)
