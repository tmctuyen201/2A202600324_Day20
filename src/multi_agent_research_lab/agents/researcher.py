"""Researcher agent — collects sources and writes research notes."""

from __future__ import annotations

import logging

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.observability.tracing import trace_span
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.services.search_client import SearchClient

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """You are a research assistant. Given a set of source snippets, write
concise, factual research notes (300-500 words). Cite sources by title. Focus on key facts,
definitions, and recent developments. Do not editorialize."""


class ResearcherAgent(BaseAgent):
    """Collects sources and creates concise research notes."""

    name = AgentName.RESEARCHER

    def __init__(self) -> None:
        self._search = SearchClient()
        self._llm = LLMClient()

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.sources` and `state.research_notes`."""

        with trace_span("researcher.run", {"query": state.request.query}) as span:
            logger.info("ResearcherAgent: searching for '%s'", state.request.query)

            # 1. Fetch sources
            sources = self._search.search(
                query=state.request.query,
                max_results=state.request.max_sources,
            )
            state.sources = sources

            # 2. Build context from snippets
            snippets = "\n\n".join(
                f"[{i + 1}] {doc.title}\n{doc.snippet}" for i, doc in enumerate(sources)
            )
            user_prompt = (
                f"Query: {state.request.query}\n\n"
                f"Sources:\n{snippets}\n\n"
                "Write research notes based on the sources above."
            )

            # 3. Generate notes via LLM
            response = self._llm.complete(_SYSTEM_PROMPT, user_prompt)
            state.research_notes = response.content

            # 4. Record result
            state.agent_results.append(
                AgentResult(
                    agent=AgentName.RESEARCHER,
                    content=response.content,
                    metadata={
                        "source_count": len(sources),
                        "input_tokens": response.input_tokens,
                        "output_tokens": response.output_tokens,
                        "cost_usd": response.cost_usd,
                    },
                )
            )
            span["source_count"] = len(sources)
            logger.info("ResearcherAgent: done, %d sources", len(sources))

        return state
