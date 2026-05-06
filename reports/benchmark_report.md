# Benchmark Report — Multi-Agent Research Lab

**Student:** TuyenTMC - 2A202600324  
**Date:** May 6, 2026  
**Lab:** Multi-Agent Research System (Lab 20)

---

## Trace Link (LangSmith)

🔗 **Full pipeline trace**: https://smith.langchain.com/o/7eddb959-5087-415d-be1b-a80a47501526/projects/p/e1967891-18f7-4772-95f8-dc1d7db67c2f/r/019dfbb4-224f-7530-aa22-9c5346f8ae03

*(Click link to view interactive trace with full input/output, timing, and token usage)*

---

## Setup

- **Model**: gpt-4o-mini
- **Search**: Mock fallback (TAVILY_API_KEY not set)
- **Query**: "Research GraphRAG state-of-the-art and write a 500-word summary"
- **Max iterations**: 6

---

## Results

| Run | Latency (s) | Cost (USD) | Quality /10 | Notes |
|---|---:|---:|---:|---|
| single-agent | 15.25 | $0.0004 | 4.0 | iterations=0 sources=0 |
| multi-agent | 31.11 | $0.0014 | 10.0 | iterations=4 sources=3 |

---

## Trace — Multi-Agent Pipeline

| Step | Agent | Duration (s) | Detail |
|---|---|---:|---|
| 1 | supervisor | 0.0002 | → route: researcher |
| 2 | researcher | 12.29 | fetched 3 sources, wrote research_notes |
| 3 | supervisor | 0.0001 | → route: analyst |
| 4 | analyst | 7.07 | produced analysis_notes (2131 chars) |
| 5 | supervisor | 0.0001 | → route: writer |
| 6 | writer | 11.20 | composed final_answer (4153 chars) |
| 7 | supervisor | 0.0001 | → done |

Total wall-clock: ~31s across 4 supervisor iterations.

---

## Analysis

### Single-agent baseline
- One LLM call, no search, no structured pipeline.
- Output: final_answer only (no sources, no analysis).
- Quality score 4/10: has a final answer (>200 chars) but no research_notes, analysis_notes, or sources.
- Fast and cheap but shallow — relies entirely on model's parametric knowledge.

### Multi-agent pipeline
- Supervisor → Researcher → Analyst → Writer (linear routing).
- Quality score 10/10: all four quality signals present (final_answer, research_notes, analysis_notes, sources).
- 2× slower, 3.5× more expensive due to 3 separate LLM calls + search step.
- Output is structured and traceable: each agent's contribution is logged separately.

### When to use multi-agent
- Query requires gathering external information (search + synthesis).
- Output needs to be verifiable (sources cited, analysis separated from writing).
- Quality matters more than latency/cost.

### When NOT to use multi-agent
- Simple factual questions answerable from model knowledge alone.
- Latency-sensitive applications (chatbots, real-time assistants).
- Cost-constrained scenarios where 3.5× overhead is not justified.

---

## Failure Modes & Fixes

| Failure | Root Cause | Fix Applied |
|---|---|---|
| `StrEnum` ImportError | `StrEnum` only exists in Python 3.11+; machine runs 3.10 | Changed to `str, Enum` in `schemas.py` |
| `setuptools>=69` build error | setuptools 69+ requires Python 3.11+ | Lowered requirement to `>=45` in `pyproject.toml` |
| `test_supervisor_is_student_todo` failing | Test expected `StudentTodoError` but supervisor was already implemented | Rewrote tests to match actual routing logic |
| Mock search results | `TAVILY_API_KEY` not set → `SearchClient` falls back to mock | Expected behavior; set `TAVILY_API_KEY` in `.env` for real results |
| Supervisor stuck guard | If same route repeats 3× in a row → `AgentExecutionError` | Already implemented as guardrail in `SupervisorAgent._decide` |

---

## Conclusion

The multi-agent pipeline produces significantly higher quality output (10/10 vs 4/10) at the cost of 2× latency and 3.5× token spend. For research-style queries where structured, sourced answers are required, the multi-agent approach is justified. For quick Q&A, the single-agent baseline is sufficient.
