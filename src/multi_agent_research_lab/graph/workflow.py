"""LangGraph multi-agent workflow."""

from __future__ import annotations

import logging
from typing import Any

from multi_agent_research_lab.agents.analyst import AnalystAgent
from multi_agent_research_lab.agents.researcher import ResearcherAgent
from multi_agent_research_lab.agents.supervisor import DONE, SupervisorAgent
from multi_agent_research_lab.agents.writer import WriterAgent
from multi_agent_research_lab.core.schemas import AgentName
from multi_agent_research_lab.core.state import ResearchState

logger = logging.getLogger(__name__)


class MultiAgentWorkflow:
    """Builds and runs the multi-agent graph.

    Uses LangGraph StateGraph when available; falls back to a plain Python
    loop so the skeleton works even without the llm extra installed.
    """

    def __init__(self) -> None:
        self._supervisor = SupervisorAgent()
        self._researcher = ResearcherAgent()
        self._analyst = AnalystAgent()
        self._writer = WriterAgent()

    # ------------------------------------------------------------------
    # LangGraph graph construction
    # ------------------------------------------------------------------

    def build(self) -> Any:
        """Create and return a compiled LangGraph StateGraph."""

        try:
            from langgraph.graph import END, StateGraph  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError("Run: pip install -e '.[llm]'") from exc

        # LangGraph works with plain dicts; we convert to/from ResearchState
        def _supervisor_node(state_dict: dict[str, Any]) -> dict[str, Any]:
            state = ResearchState.model_validate(state_dict)
            state = self._supervisor.run(state)
            return state.model_dump()

        def _researcher_node(state_dict: dict[str, Any]) -> dict[str, Any]:
            state = ResearchState.model_validate(state_dict)
            state = self._researcher.run(state)
            return state.model_dump()

        def _analyst_node(state_dict: dict[str, Any]) -> dict[str, Any]:
            state = ResearchState.model_validate(state_dict)
            state = self._analyst.run(state)
            return state.model_dump()

        def _writer_node(state_dict: dict[str, Any]) -> dict[str, Any]:
            state = ResearchState.model_validate(state_dict)
            state = self._writer.run(state)
            return state.model_dump()

        def _route(state_dict: dict[str, Any]) -> str:
            """Conditional edge: read last route from route_history."""
            history = state_dict.get("route_history", [])
            if not history:
                return AgentName.RESEARCHER
            last = history[-1]
            if last == DONE:
                return END
            return last

        graph = StateGraph(dict)
        graph.add_node(AgentName.SUPERVISOR, _supervisor_node)
        graph.add_node(AgentName.RESEARCHER, _researcher_node)
        graph.add_node(AgentName.ANALYST, _analyst_node)
        graph.add_node(AgentName.WRITER, _writer_node)

        graph.set_entry_point(AgentName.SUPERVISOR)

        graph.add_conditional_edges(AgentName.SUPERVISOR, _route)

        # After each worker, return to supervisor
        for worker in (AgentName.RESEARCHER, AgentName.ANALYST, AgentName.WRITER):
            graph.add_edge(worker, AgentName.SUPERVISOR)

        return graph.compile()

    # ------------------------------------------------------------------
    # Simple Python-loop fallback (no LangGraph required)
    # ------------------------------------------------------------------

    def run(self, state: ResearchState) -> ResearchState:
        """Execute the workflow and return final state.

        Tries LangGraph first; falls back to a plain loop if not installed.
        """

        try:
            compiled = self.build()
            result_dict = compiled.invoke(state.model_dump())
            return ResearchState.model_validate(result_dict)
        except ImportError:
            logger.warning("LangGraph not installed — running plain Python loop")
            return self._run_loop(state)

    def _run_loop(self, state: ResearchState) -> ResearchState:
        """Fallback: run supervisor → worker loop without LangGraph."""

        _workers = {
            AgentName.RESEARCHER: self._researcher,
            AgentName.ANALYST: self._analyst,
            AgentName.WRITER: self._writer,
        }

        while True:
            state = self._supervisor.run(state)
            last_route = state.route_history[-1] if state.route_history else DONE

            if last_route == DONE:
                logger.info("Workflow complete after %d iterations", state.iteration)
                break

            worker = _workers.get(last_route)
            if worker is None:
                logger.error("Unknown route: %s", last_route)
                break

            state = worker.run(state)

        return state
