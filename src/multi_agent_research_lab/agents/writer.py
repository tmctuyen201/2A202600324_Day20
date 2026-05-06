"""Writer agent — synthesises final answer from research and analysis."""

from __future__ import annotations

import logging

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.errors import AgentExecutionError
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.observability.tracing import trace_span
from multi_agent_research_lab.services.llm_client import LLMClient

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a technical writer. Synthesise the research notes and analysis
into a clear, well-structured response for {audience}. Target length: ~500 words.
Include a brief introduction, main body with sub-sections, and a conclusion.
Cite sources by title where relevant."""


class WriterAgent(BaseAgent):
    """Produces final answer from research and analysis notes."""

    name = AgentName.WRITER

    def __init__(self) -> None:
        self._llm = LLMClient()

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.final_answer`."""

        if not state.research_notes:
            raise AgentExecutionError("WriterAgent requires research_notes")
        if not state.analysis_notes:
            raise AgentExecutionError("WriterAgent requires analysis_notes — run AnalystAgent first")

        with trace_span("writer.run") as span:
            logger.info("WriterAgent: composing final answer")

            system = _SYSTEM_PROMPT.format(audience=state.request.audience)
            user_prompt = (
                f"Original query: {state.request.query}\n\n"
                f"Research notes:\n{state.research_notes}\n\n"
                f"Analysis:\n{state.analysis_notes}\n\n"
                "Write the final response."
            )
            response = self._llm.complete(system, user_prompt)
            state.final_answer = response.content

            state.agent_results.append(
                AgentResult(
                    agent=AgentName.WRITER,
                    content=response.content,
                    metadata={
                        "input_tokens": response.input_tokens,
                        "output_tokens": response.output_tokens,
                        "cost_usd": response.cost_usd,
                    },
                )
            )
            span["answer_length"] = len(response.content)
            logger.info("WriterAgent: done")

        return state
