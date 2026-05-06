"""Tracing hooks.

Supports three modes (auto-detected from environment):
  1. LangSmith  — if LANGSMITH_API_KEY is set
  2. JSON file  — always writes spans to reports/traces.jsonl as a fallback
  3. In-memory  — minimal span dict used by agents for state.trace
"""

from __future__ import annotations

import json
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter
from typing import Any

from multi_agent_research_lab.core.config import get_settings

logger = logging.getLogger(__name__)

_TRACE_FILE = Path("reports/traces.jsonl")


@contextmanager
def trace_span(name: str, attributes: dict[str, Any] | None = None) -> Iterator[dict[str, Any]]:
    """Context manager that times a span and persists it.

    Usage::

        with trace_span("researcher.run", {"query": q}) as span:
            span["source_count"] = 5   # add extra fields mid-span
    """

    settings = get_settings()
    started = perf_counter()
    span: dict[str, Any] = {"name": name, "attributes": attributes or {}, "duration_seconds": None}

    try:
        yield span
    finally:
        span["duration_seconds"] = round(perf_counter() - started, 4)
        _persist_span(span, settings)


# ------------------------------------------------------------------
# Persistence helpers
# ------------------------------------------------------------------

def _persist_span(span: dict[str, Any], settings: Any) -> None:
    """Write span to LangSmith (if configured) and/or local JSONL file."""

    # 1. LangSmith
    if settings.langsmith_api_key:
        _try_langsmith(span, settings)

    # 2. Local JSONL fallback
    _write_jsonl(span)


def _try_langsmith(span: dict[str, Any], settings: Any) -> None:
    try:
        import langsmith  # type: ignore[import-untyped]  # noqa: F401
        # LangSmith auto-traces LangChain/LangGraph calls via env vars.
        # For custom spans we just log; full SDK integration is optional.
        logger.debug("LangSmith project=%s span=%s", settings.langsmith_project, span["name"])
    except ImportError:
        logger.debug("langsmith package not installed — skipping LangSmith tracing")


def _write_jsonl(span: dict[str, Any]) -> None:
    try:
        _TRACE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with _TRACE_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(span) + "\n")
    except OSError as exc:
        logger.warning("Could not write trace file: %s", exc)
