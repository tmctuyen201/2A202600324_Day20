from multi_agent_research_lab.agents import SupervisorAgent
from multi_agent_research_lab.agents.critic import CriticAgent
from multi_agent_research_lab.core.errors import StudentTodoError
from multi_agent_research_lab.core.schemas import AgentName, ResearchQuery
from multi_agent_research_lab.core.state import ResearchState
import pytest


def test_supervisor_routes_to_researcher_first() -> None:
    """Supervisor should route to researcher when research_notes is missing."""
    state = ResearchState(request=ResearchQuery(query="Explain multi-agent systems"))
    result = SupervisorAgent().run(state)
    assert result.route_history[-1] == AgentName.RESEARCHER
    assert result.iteration == 1


def test_supervisor_routes_to_analyst_after_research() -> None:
    """Supervisor should route to analyst when research_notes is present but analysis_notes is not."""
    state = ResearchState(request=ResearchQuery(query="Explain multi-agent systems"))
    state.research_notes = "Some research notes"
    result = SupervisorAgent().run(state)
    assert result.route_history[-1] == AgentName.ANALYST


def test_supervisor_routes_to_writer_after_analysis() -> None:
    """Supervisor should route to writer when both notes are present."""
    state = ResearchState(request=ResearchQuery(query="Explain multi-agent systems"))
    state.research_notes = "Some research notes"
    state.analysis_notes = "Some analysis notes"
    result = SupervisorAgent().run(state)
    assert result.route_history[-1] == AgentName.WRITER


def test_supervisor_done_when_all_present() -> None:
    """Supervisor should return done when all outputs are present."""
    state = ResearchState(request=ResearchQuery(query="Explain multi-agent systems"))
    state.research_notes = "Some research notes"
    state.analysis_notes = "Some analysis notes"
    state.final_answer = "The final answer"
    result = SupervisorAgent().run(state)
    assert result.route_history[-1] == "done"


def test_critic_is_student_todo() -> None:
    """CriticAgent is bonus work and should still raise StudentTodoError."""
    state = ResearchState(request=ResearchQuery(query="Explain multi-agent systems"))
    with pytest.raises(StudentTodoError):
        CriticAgent().run(state)
