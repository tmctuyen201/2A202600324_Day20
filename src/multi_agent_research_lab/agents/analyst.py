"""Analyst agent — turns research notes into structured insights."""

from __future__ import annotations

import logging

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.errors import AgentExecutionError
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.observability.tracing import trace_span
from multi_agent_research_lab.services.llm_client import LLMClient

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a critical analyst. Given research notes, produce a structured analysis:
1. Key claims (bullet list)
2. Strengths / supporting evidence
3. Weaknesses / gaps or conflicting evidence
4. Overall assessment (2-3 sentences)
Be concise and objective."""


class AnalystAgent(BaseAgent):
    """Turns research notes into structured insights."""

    name = AgentName.ANALYST

    def __init__(self) -> None:
        self._llm = LLMClient()

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.analysis_notes`."""

        if not state.research_notes:
            raise AgentExecutionError("AnalystAgent requires research_notes — run ResearcherAgent first")

        with trace_span("analyst.run") as span:
            logger.info("AnalystAgent: analysing research notes")

            user_prompt = (
                f"Research notes:\n{state.research_notes}\n\n"
                "Produce a structured analysis as described."
            )
            response = self._llm.complete(_SYSTEM_PROMPT, user_prompt)
            state.analysis_notes = response.content

            state.agent_results.append(
                AgentResult(
                    agent=AgentName.ANALYST,
                    content=response.content,
                    metadata={
                        "input_tokens": response.input_tokens,
                        "output_tokens": response.output_tokens,
                        "cost_usd": response.cost_usd,
                    },
                )
            )
            span["analysis_length"] = len(response.content)
            logger.info("AnalystAgent: done")

        return state
