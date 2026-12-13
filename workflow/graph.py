from langgraph.graph import StateGraph, END
from state import AgentifyState
from agents.prompts import *
from utils.llm import call_gemini
from utils.logger import save_session
import uuid
from datetime import datetime

def requirement_analyst_node(state: AgentifyState):
    try:
        result = call_gemini(REQUIREMENT_ANALYST_PROMPT, state["original_requirement"])
        return {
            "requirement_analysis": result,
            "current_agent": "Requirement Analyst",
            "messages": [{"agent": "Requirement Analyst", "output": result}],
            "status": "running"
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def user_story_node(state: AgentifyState):
    try:
        context = {
            "analysis": state.get("requirement_analysis"),
            "original_requirement": state["original_requirement"],
            "human_feedback": state.get("human_feedback")
        }
        result = call_gemini(USER_STORY_PROMPT, str(context))
        return {
            "user_stories": result.get("user_stories", []),
            "current_agent": "User Story Agent",
            "messages": [{"agent": "User Story Agent", "output": result}]
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def acceptance_criteria_node(state: AgentifyState):
    try:
        result = call_gemini(ACCEPTANCE_CRITERIA_PROMPT, str(state.get("user_stories")))
        return {
            "acceptance_criteria": result.get("acceptance_criteria", {}),
            "current_agent": "Acceptance Criteria Agent",
            "messages": [{"agent": "Acceptance Criteria Agent", "output": result}]
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def quality_node(state: AgentifyState):
    try:
        context = {
            "user_stories": state.get("user_stories"),
            "acceptance_criteria": state.get("acceptance_criteria"),
            "analysis": state.get("requirement_analysis")
        }
        result = call_gemini(QUALITY_PROMPT, str(context))
        return {
            "quality_report": result,
            "current_agent": "Quality Agent",
            "messages": [{"agent": "Quality Agent", "output": result}]
        }
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def documentation_node(state: AgentifyState):
    try:
        context = {
            "analysis": state.get("requirement_analysis"),
            "user_stories": state.get("user_stories"),
            "acceptance_criteria": state.get("acceptance_criteria"),
            "quality_report": state.get("quality_report"),
            "revision_count": state.get("revision_count", 0),
            "session_id": state["session_id"]
        }
        doc = call_gemini(DOCUMENTATION_PROMPT, str(context), expect_json=False)
        
        new_state = {
            "final_document": doc,
            "current_agent": "Documentation Agent",
            "status": "ready_for_review",
            "messages": [{"agent": "Documentation Agent", "output": "Final document generated successfully"}]
        }
        
        # Auto-save
        save_session({**state, **new_state})
        return new_state
        
    except Exception as e:
        return {"status": "error", "error_message": str(e)}

def should_continue(state: AgentifyState):
    if state.get("status") == "error":
        return "end"
    
    report = state.get("quality_report") or {}
    recommendation = report.get("overall_recommendation", "")
    revision_count = state.get("revision_count", 0)

    if recommendation == "Needs revision" and revision_count < 2:
        return "revise"
    return "document"

def increment_revision(state: AgentifyState):
    return {
        "revision_count": state.get("revision_count", 0) + 1,
        "status": "needs_revision",
        "messages": [{"agent": "Orchestrator", "output": f"Revision round {state.get('revision_count', 0) + 1} started"}]
    }

# ===== Build Graph =====
workflow = StateGraph(AgentifyState)

workflow.add_node("requirement_analyst", requirement_analyst_node)
workflow.add_node("user_story", user_story_node)
workflow.add_node("acceptance_criteria", acceptance_criteria_node)
workflow.add_node("quality", quality_node)
workflow.add_node("documentation", documentation_node)
workflow.add_node("increment_revision", increment_revision)

workflow.set_entry_point("requirement_analyst")

workflow.add_edge("requirement_analyst", "user_story")
workflow.add_edge("user_story", "acceptance_criteria")
workflow.add_edge("acceptance_criteria", "quality")

workflow.add_conditional_edges(
    "quality",
    should_continue,
    {
        "revise": "increment_revision",
        "document": "documentation",
        "end": END
    }
)

workflow.add_edge("increment_revision", "user_story")
workflow.add_edge("documentation", END)

app_graph = workflow.compile()