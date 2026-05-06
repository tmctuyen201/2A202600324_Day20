# Lab 20 Submission Checklist

## ✅ Deliverables

### 1. GitHub Repo
- [ ] Push code to personal GitHub repo
- [ ] Include all source files in `src/`
- [ ] Include tests in `tests/`
- [ ] Include `.env.example` (NOT `.env` with real keys!)
- [ ] Include `reports/benchmark_report.md`

**Repo structure:**
```
your-repo/
├── src/multi_agent_research_lab/
├── tests/
├── reports/
│   └── benchmark_report.md
├── README.md
├── pyproject.toml
└── .env.example
```

---

### 2. Screenshot Trace hoặc Link Trace

**Option A: LangSmith Link** (recommended)
```
https://smith.langchain.com/o/7eddb959-5087-415d-be1b-a80a47501526/projects/p/e1967891-18f7-4772-95f8-dc1d7db67c2f/r/019dfbb4-224f-7530-aa22-9c5346f8ae03
```

**Option B: Screenshot**
- Take screenshot of LangSmith trace view (tree + timing)
- Save as `reports/trace_screenshot.png`
- Include in repo

**What to show:**
- Full pipeline: supervisor → researcher → analyst → writer
- Timing for each step
- Input/output preview

---

### 3. Benchmark Report

**File:** `reports/benchmark_report.md`

**Must include:**
- [ ] Results table (single-agent vs multi-agent)
- [ ] Latency comparison
- [ ] Cost comparison
- [ ] Quality score comparison
- [ ] Trace breakdown (step-by-step timing)
- [ ] Analysis: when to use / not use multi-agent
- [ ] Failure modes & fixes section

**Current report:** ✅ Complete

---

### 4. Failure Mode Explanation

**Already included in `reports/benchmark_report.md`:**

| Failure | Root Cause | Fix |
|---|---|---|
| `StrEnum` ImportError | Python 3.10 doesn't have `StrEnum` | Changed to `str, Enum` |
| `setuptools>=69` error | Requires Python 3.11+ | Lowered to `>=45` |
| Test failing | Expected `StudentTodoError` but code was implemented | Rewrote tests |
| Mock search | No `TAVILY_API_KEY` | Expected fallback behavior |
| Stuck guard | Same route 3× → infinite loop | Implemented in supervisor |

---

## 🎯 Verification Steps

### Run these before submitting:

```bash
# 1. Tests pass
.venv/bin/pytest -v

# 2. Baseline works
.venv/bin/python -m multi_agent_research_lab.cli baseline \
  --query "Test query"

# 3. Multi-agent works
.venv/bin/python -m multi_agent_research_lab.cli multi-agent \
  --query "Test query"

# 4. Benchmark works
.venv/bin/python -m multi_agent_research_lab.cli benchmark \
  --query "Test query"

# 5. Report exists
cat reports/benchmark_report.md
```

---

## 📝 Optional (Bonus Points)

- [ ] `EXIT_TICKET.md` with answers to 2 questions
- [ ] Real search with Tavily API (not mock)
- [ ] Additional metrics (citation coverage, failure rate)
- [ ] Implement `CriticAgent` for fact-checking
- [ ] Add more test coverage
- [ ] Docker setup working
- [ ] CI/CD pipeline (GitHub Actions)

---

## 🚀 Submission

1. **Push to GitHub:**
   ```bash
   git add .
   git commit -m "Complete Lab 20: Multi-Agent Research System"
   git push origin main
   ```

2. **Submit:**
   - GitHub repo URL
   - LangSmith trace link (or screenshot)
   - Confirm `reports/benchmark_report.md` is in repo

3. **Peer Review:**
   - Use `docs/peer_review_rubric.md`
   - Review another team's submission

---

## ✅ Current Status

All core deliverables are **COMPLETE**:
- ✅ Code working (8/8 tests pass)
- ✅ LangSmith trace link available
- ✅ Benchmark report complete with failure modes
- ✅ Exit ticket answered

**Ready to submit!** 🎉
