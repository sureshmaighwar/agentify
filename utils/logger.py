import os
import json
from datetime import datetime
from config import DATA_DIR

os.makedirs(DATA_DIR, exist_ok=True)

def save_session(state: dict):
    session_id = state["session_id"]
    filename = f"{DATA_DIR}/{session_id}.json"
    
    # Make a serializable copy
    data = {
        "session_id": state["session_id"],
        "timestamp": state["timestamp"],
        "original_requirement": state["original_requirement"],
        "revision_count": state["revision_count"],
        "status": state["status"],
        "requirement_analysis": state.get("requirement_analysis"),
        "user_stories": state.get("user_stories"),
        "acceptance_criteria": state.get("acceptance_criteria"),
        "quality_report": state.get("quality_report"),
        "final_document": state.get("final_document"),
        "messages": state.get("messages", [])
    }
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    return filename