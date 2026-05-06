"""LLM client abstraction.

Production note: agents should depend on this interface instead of importing an SDK directly.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from tenacity import retry, stop_after_attempt, wait_exponential

from multi_agent_research_lab.core.config import get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LLMResponse:
    content: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: float | None = None


# Cost per 1k tokens (gpt-4o-mini, as of 2024)
_COST_PER_1K = {"input": 0.000150, "output": 0.000600}


def _estimate_cost(input_tokens: int, output_tokens: int) -> float:
    return (input_tokens * _COST_PER_1K["input"] + output_tokens * _COST_PER_1K["output"]) / 1000


class LLMClient:
    """Provider-agnostic LLM client — backed by OpenAI."""

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is not set in .env")

        # Import lazily so the skeleton still loads without the llm extra installed
        try:
            from openai import OpenAI  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError("Run: pip install -e '.[llm]'") from exc

        self._client = OpenAI(api_key=settings.openai_api_key)
        self._model = settings.openai_model
        self._timeout = settings.timeout_seconds

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def complete(self, system_prompt: str, user_prompt: str) -> LLMResponse:
        """Return a model completion with retry, timeout, and token logging."""

        logger.debug("LLMClient.complete model=%s", self._model)

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            timeout=self._timeout,
        )

        choice = response.choices[0]
        usage = response.usage
        input_tokens = usage.prompt_tokens if usage else None
        output_tokens = usage.completion_tokens if usage else None
        cost = (
            _estimate_cost(input_tokens, output_tokens)
            if input_tokens is not None and output_tokens is not None
            else None
        )

        logger.info(
            "LLM response: in=%s out=%s cost=$%.6f",
            input_tokens,
            output_tokens,
            cost or 0,
        )

        return LLMResponse(
            content=choice.message.content or "",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost,
        )
