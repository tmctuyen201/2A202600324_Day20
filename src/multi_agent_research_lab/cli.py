"""Command-line entrypoint for the lab starter."""

from __future__ import annotations

from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.schemas import ResearchQuery
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.evaluation.benchmark import run_benchmark
from multi_agent_research_lab.evaluation.report import render_markdown_report
from multi_agent_research_lab.graph.workflow import MultiAgentWorkflow
from multi_agent_research_lab.observability.logging import configure_logging
from multi_agent_research_lab.services.llm_client import LLMClient
from multi_agent_research_lab.services.storage import LocalArtifactStore

app = typer.Typer(help="Multi-Agent Research Lab CLI")
console = Console()


def _init() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)


@app.command()
def baseline(
    query: Annotated[str, typer.Option("--query", "-q", help="Research query")],
) -> None:
    """Run a single-agent baseline (LLM only, no search or multi-agent pipeline)."""

    _init()
    request = ResearchQuery(query=query)
    state = ResearchState(request=request)

    try:
        llm = LLMClient()
        response = llm.complete(
            system_prompt="You are a helpful research assistant. Answer the query as best you can.",
            user_prompt=query,
        )
        state.final_answer = response.content
    except StudentTodoError as exc:
        state.final_answer = f"[TODO not implemented] {exc}"

    console.print(Panel.fit(state.final_answer or "", title="Single-Agent Baseline"))


@app.command("multi-agent")
def multi_agent(
    query: Annotated[str, typer.Option("--query", "-q", help="Research query")],
) -> None:
    """Run the full multi-agent workflow (Supervisor → Researcher → Analyst → Writer)."""

    _init()
    state = ResearchState(request=ResearchQuery(query=query))
    workflow = MultiAgentWorkflow()
    try:
        result = workflow.run(state)
    except StudentTodoError as exc:
        console.print(Panel.fit(str(exc), title="Expected TODO", style="yellow"))
        raise typer.Exit(code=2) from exc

    console.print(Panel.fit(result.final_answer or "(no answer)", title="Multi-Agent Result"))
    console.print(result.model_dump_json(indent=2))


@app.command()
def benchmark(
    query: Annotated[str, typer.Option("--query", "-q", help="Research query")],
    save: Annotated[bool, typer.Option("--save/--no-save", help="Save report to reports/")] = True,
) -> None:
    """Benchmark single-agent baseline vs multi-agent pipeline and print a comparison table."""

    _init()

    # --- Single-agent runner ---
    def _baseline_runner(q: str) -> ResearchState:
        req = ResearchQuery(query=q)
        s = ResearchState(request=req)
        llm = LLMClient()
        resp = llm.complete(
            system_prompt="You are a helpful research assistant. Answer the query as best you can.",
            user_prompt=q,
        )
        s.final_answer = resp.content
        from multi_agent_research_lab.core.schemas import AgentName, AgentResult
        s.agent_results.append(
            AgentResult(
                agent=AgentName.WRITER,
                content=resp.content,
                metadata={
                    "input_tokens": resp.input_tokens,
                    "output_tokens": resp.output_tokens,
                    "cost_usd": resp.cost_usd,
                },
            )
        )
        return s

    # --- Multi-agent runner ---
    def _multi_runner(q: str) -> ResearchState:
        s = ResearchState(request=ResearchQuery(query=q))
        return MultiAgentWorkflow().run(s)

    console.print("[bold]Running single-agent baseline...[/bold]")
    _, metrics_single = run_benchmark("single-agent", query, _baseline_runner)

    console.print("[bold]Running multi-agent pipeline...[/bold]")
    _, metrics_multi = run_benchmark("multi-agent", query, _multi_runner)

    # --- Rich table ---
    table = Table(title="Benchmark Results")
    table.add_column("Run", style="cyan")
    table.add_column("Latency (s)", justify="right")
    table.add_column("Cost (USD)", justify="right")
    table.add_column("Quality /10", justify="right")
    table.add_column("Notes")

    for m in (metrics_single, metrics_multi):
        table.add_row(
            m.run_name,
            f"{m.latency_seconds:.2f}",
            f"${m.estimated_cost_usd:.6f}" if m.estimated_cost_usd else "n/a",
            f"{m.quality_score:.1f}" if m.quality_score is not None else "n/a",
            m.notes,
        )
    console.print(table)

    # --- Save markdown report ---
    if save:
        report_md = render_markdown_report([metrics_single, metrics_multi])
        store = LocalArtifactStore()
        path = store.write_text("benchmark_report.md", report_md)
        console.print(f"\n[green]Report saved to {path}[/green]")


if __name__ == "__main__":
    app()
