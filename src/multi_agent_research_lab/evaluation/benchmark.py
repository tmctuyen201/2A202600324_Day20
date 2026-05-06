"""Benchmark runner — single-agent vs multi-agent comparison."""

from __future__ import annotations

import logging
from time import perf_counter
from typing import Callable

from multi_agent_research_lab.core.schemas import BenchmarkMetrics
from multi_agent_research_lab.core.state import ResearchState

logger = logging.getLogger(__name__)

Runner = Callable[[str], ResearchState]


def run_benchmark(
    run_name: str,
    query: str,
    runner: Runner,
) -> tuple[ResearchState, BenchmarkMetrics]:
    """Measure latency, token cost, and a simple quality proxy.

    Quality score heuristic (0-10):
      - +4 if final_answer is present and > 200 chars
      - +3 if research_notes is present
      - +2 if analysis_notes is present
      - +1 if at least one source was collected
    """

    logger.info("Benchmark '%s' starting", run_name)
    started = perf_counter()
    state = runner(query)
    latency = perf_counter() - started

    # Aggregate token cost across all agent results
    total_cost: float | None = None
    for result in state.agent_results:
        cost = result.metadata.get("cost_usd")
        if cost is not None:
            total_cost = (total_cost or 0.0) + cost

    # Simple quality heuristic
    quality = 0.0
    if state.final_answer and len(state.final_answer) > 200:
        quality += 4
    if state.research_notes:
        quality += 3
    if state.analysis_notes:
        quality += 2
    if state.sources:
        quality += 1

    metrics = BenchmarkMetrics(
        run_name=run_name,
        latency_seconds=round(latency, 3),
        estimated_cost_usd=round(total_cost, 6) if total_cost is not None else None,
        quality_score=quality,
        notes=f"iterations={state.iteration} sources={len(state.sources)}",
    )
    logger.info(
        "Benchmark '%s' done: latency=%.2fs quality=%.1f cost=%s",
        run_name,
        latency,
        quality,
        f"${total_cost:.6f}" if total_cost else "n/a",
    )
    return state, metrics
