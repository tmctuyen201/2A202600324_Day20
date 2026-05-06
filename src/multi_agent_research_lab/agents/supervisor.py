"""Supervisor / router — decides which worker runs next."""

from __future__ import annotations

import logging

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.errors import AgentExecutionError
from multi_agent_research_lab.core.schemas import AgentName
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.observability.tracing import trace_span

logger = logging.getLogger(__name__)

# Sentinel value written to route_history to signal the workflow should stop
DONE = "done"


class SupervisorAgent(BaseAgent):
    """Decides which worker should run next and when to stop."""

    name = AgentName.SUPERVISOR

    def run(self, state: ResearchState) -> ResearchState:
        """Append the next route to `state.route_history`.

        Routing policy (simple linear pipeline):
          1. researcher  — if research_notes is missing
          2. analyst     — if analysis_notes is missing
          3. writer      — if final_answer is missing
          4. done        — all outputs present

        Guardrails:
          - Stops after max_iterations to prevent infinite loops.
          - Raises AgentExecutionError if stuck (same route repeated too many times).
        """

        settings = get_settings()

        with trace_span("supervisor.run", {"iteration": state.iteration}):
            if state.iteration >= settings.max_iterations:
                logger.warning("Supervisor: max_iterations=%d reached, forcing done", settings.max_iterations)
                state.record_route(DONE)
                return state

            # Detect repeated failures (same route 3 times in a row)
            if len(state.route_history) >= 3 and len(set(state.route_history[-3:])) == 1:
                last = state.route_history[-1]
                raise AgentExecutionError(
                    f"Supervisor: route '{last}' repeated 3 times — agent appears stuck"
                )

            next_route = self._decide(state)
            state.record_route(next_route)
            logger.info("Supervisor: iteration=%d → %s", state.iteration, next_route)

        return state

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _decide(self, state: ResearchState) -> str:
        if state.research_notes is None:
            return AgentName.RESEARCHER
        if state.analysis_notes is None:
            return AgentName.ANALYST
        if state.final_answer is None:
            return AgentName.WRITER
        return DONE
