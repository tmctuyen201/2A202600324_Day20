"""Search client abstraction for ResearcherAgent.

Uses Tavily if TAVILY_API_KEY is set, otherwise falls back to a local mock
so the workflow runs without an external dependency.
"""

from __future__ import annotations

import logging

from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.schemas import SourceDocument

logger = logging.getLogger(__name__)


class SearchClient:
    """Provider-agnostic search client — Tavily or mock fallback."""

    def __init__(self) -> None:
        settings = get_settings()
        self._tavily_key = settings.tavily_api_key

    def search(self, query: str, max_results: int = 5) -> list[SourceDocument]:
        """Search for documents relevant to a query."""

        if self._tavily_key:
            return self._tavily_search(query, max_results)
        logger.warning("TAVILY_API_KEY not set — using mock search results")
        return self._mock_search(query, max_results)

    # ------------------------------------------------------------------
    # Tavily implementation
    # ------------------------------------------------------------------

    def _tavily_search(self, query: str, max_results: int) -> list[SourceDocument]:
        try:
            from tavily import TavilyClient  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError("Run: pip install tavily-python") from exc

        client = TavilyClient(api_key=self._tavily_key)
        response = client.search(query=query, max_results=max_results)
        results = response.get("results", [])

        docs = []
        for r in results:
            docs.append(
                SourceDocument(
                    title=r.get("title", "Untitled"),
                    url=r.get("url"),
                    snippet=r.get("content", ""),
                )
            )
        logger.info("Tavily returned %d results for query: %s", len(docs), query)
        return docs

    # ------------------------------------------------------------------
    # Mock fallback (no external dependency)
    # ------------------------------------------------------------------

    def _mock_search(self, query: str, max_results: int) -> list[SourceDocument]:
        mock_docs = [
            SourceDocument(
                title=f"Mock result {i + 1} for: {query}",
                url=f"https://example.com/result-{i + 1}",
                snippet=(
                    f"This is a mock snippet {i + 1} about '{query}'. "
                    "Replace with a real search provider for actual results."
                ),
            )
            for i in range(min(max_results, 3))
        ]
        return mock_docs
