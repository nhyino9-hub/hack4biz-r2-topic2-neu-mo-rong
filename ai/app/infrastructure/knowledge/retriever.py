"""Dual-shelf local structured RAG retriever (<100ms, importlib.resources, startup R4 check)."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from importlib import resources
from typing import Any

from app.domain.guardrails import ZERO_PERCENT_RE
from app.domain.models import KnowledgeChunk, KnowledgeShelf

SHELF_FILES: dict[KnowledgeShelf, str] = {
    "reconciliation_playbook": "reconciliation_playbook.json",
    "vpbank_official": "vpbank_official_2026_08.json",
}

_TOKEN_RE = re.compile(r"[0-9a-zA-ZÀ-ỹ_]+")


def _tokenize(text: str) -> set[str]:
    return {tok.lower() for tok in _TOKEN_RE.findall(text) if len(tok) >= 2}


def _scan_r4_zero_percent(raw_records: Sequence[Mapping[str, Any]], shelf: str) -> None:
    serialized = json.dumps(raw_records, ensure_ascii=False)
    if ZERO_PERCENT_RE.search(serialized):
        raise ValueError(
            f"R4 violation detected during startup load of shelf {shelf!r}: forbidden '0%' string."
        )


def _parse_chunk(entry: Mapping[str, Any], expected_shelf: KnowledgeShelf) -> KnowledgeChunk:
    return KnowledgeChunk(
        doc_id=str(entry["doc_id"]),
        shelf=expected_shelf,
        source_name=str(entry["source_name"]),
        effective_date=str(entry["effective_date"]),
        content=str(entry["content"]),
        unpublished_notes=[str(x) for x in entry.get("unpublished_notes", ())],
        scope_constraints=[str(x) for x in entry.get("scope_constraints", ())],
        metadata=dict(entry.get("metadata", {})),
    )


class LocalKnowledgeRetriever:
    """In-memory dual-shelf structured + hybrid lexical RAG retriever."""

    def __init__(
        self,
        *,
        required_shelves: Sequence[KnowledgeShelf] = (
            "reconciliation_playbook",
            "vpbank_official",
        ),
    ) -> None:
        self._shelves: dict[KnowledgeShelf, tuple[KnowledgeChunk, ...]] = {}
        pkg = resources.files("app.infrastructure.knowledge")

        for shelf in required_shelves:
            filename = SHELF_FILES.get(shelf)
            if not filename:
                raise ValueError(f"Unknown knowledge shelf: {shelf!r}")
            resource = pkg.joinpath(filename)
            if not resource.is_file():
                raise FileNotFoundError(
                    f"Required RAG shelf {shelf!r} missing resource file {filename!r}."
                )
            raw_text = resource.read_text(encoding="utf-8")
            raw_data = json.loads(raw_text)
            if not isinstance(raw_data, list) or not raw_data:
                raise ValueError(f"RAG shelf {shelf!r} must be a non-empty JSON list.")
            if shelf == "vpbank_official":
                _scan_r4_zero_percent(raw_data, shelf)
            self._shelves[shelf] = tuple(_parse_chunk(item, shelf) for item in raw_data)

    def retrieve(
        self,
        shelf: KnowledgeShelf,
        *,
        keys: Mapping[str, str] | None = None,
        query: str = "",
        top_k: int = 4,
    ) -> list[KnowledgeChunk]:
        chunks = self._shelves.get(shelf, ())
        if not chunks:
            return []

        key_map = {k.lower(): v.strip().upper() for k, v in (keys or {}).items() if v and v.strip()}
        query_tokens = _tokenize(query)

        scored: list[tuple[int, int, KnowledgeChunk]] = []
        for idx, chunk in enumerate(chunks):
            score = 0
            meta = chunk.metadata

            rc_key = key_map.get("root_cause_code")
            if rc_key:
                codes = {str(c).upper() for c in meta.get("root_cause_codes", ())}
                if rc_key in codes:
                    score += 10
                elif "ALL" in codes:
                    score += 2

            dt_key = key_map.get("draft_type")
            if dt_key:
                dts = {str(d).upper() for d in meta.get("draft_types", ())}
                if dt_key in dts:
                    score += 5

            svc_key = key_map.get("service") or key_map.get("service_name")
            if svc_key and str(meta.get("service_name", "")).upper() == svc_key:
                score += 12

            ch_key = key_map.get("channel") or key_map.get("channel_code")
            if ch_key:
                chs = {str(c).upper() for c in meta.get("channels", ())}
                if ch_key in chs:
                    score += 6

            if query_tokens:
                doc_tokens = _tokenize(f"{chunk.doc_id} {chunk.content} {json.dumps(meta, ensure_ascii=False)}")
                score += len(query_tokens & doc_tokens)

            scored.append((score, -idx, chunk))

        scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return [chunk for _, _, chunk in scored[: max(top_k, 1)]]
