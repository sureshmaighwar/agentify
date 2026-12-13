from typing import TypedDict, List, Dict, Optional, Literal, Annotated
import operator

class AgentifyState(TypedDict):
    original_requirement: str
    session_id: str
    timestamp: str

    requirement_analysis: Optional[Dict]
    user_stories: Optional[List[Dict]]
    acceptance_criteria: Optional[Dict]
    quality_report: Optional[Dict]
    revision_count: int

    final_document: Optional[str]

    current_agent: str
    messages: Annotated[List[Dict], operator.add]
    status: Literal["running", "needs_revision", "ready_for_review", "completed", "error"]
    error_message: Optional[str]
    human_feedback: Optional[str]