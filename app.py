import streamlit as st
import uuid
from datetime import datetime
from workflow.graph import app_graph
from state import AgentifyState
from utils.logger import save_session
import json

st.set_page_config(
    page_title="Agentify",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🤖 Agentify")
st.caption("Multi-Agent Requirements Engineering System • Powered by Gemini 2.5 Flash")

# Initialize session state
if "stage" not in st.session_state:
    st.session_state.stage = "input"
if "final_state" not in st.session_state:
    st.session_state.final_state = None

# ========== SIDEBAR ==========
with st.sidebar:
    st.header("About Agentify")
    st.markdown("""
    **Agents:**
    - Requirement AnalystH
    - User Story AgentR
    - Acceptance Criteria Agent
    - Quality & Consistency Agent
    - Documentation Agent
    
    **Max Revisions:** 2  
    **Model:** Gemini 2.5 Flash
    """)
    st.divider()
    if st.button("🔄 New Session"):
        st.session_state.stage = "input"
        st.session_state.final_state = None
        st.rerun()

# ========== STAGE: INPUT ==========
if st.session_state.stage == "input":
    st.subheader("Enter Your Requirement")
    
    requirement = st.text_area(
        "Describe the feature or system you need (natural language is fine):",
        height=200,
        placeholder="Example: Users should be able to securely log in and view their real-time account balance with transaction history..."
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        start = st.button("🚀 Start Agents", type="primary", use_container_width=True)
    
    if start:
        if not requirement.strip():
            st.warning("Please enter a requirement.")
        else:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.info("Initializing agents...")
            progress_bar.progress(10)
            
            initial_state: AgentifyState = {
                "original_requirement": requirement.strip(),
                "session_id": str(uuid.uuid4()),
                "timestamp": datetime.now().isoformat(),
                "requirement_analysis": None,
                "user_stories": None,
                "acceptance_criteria": None,
                "quality_report": None,
                "revision_count": 0,
                "final_document": None,
                "current_agent": "Starting",
                "messages": [],
                "status": "running",
                "error_message": None,
                "human_feedback": None
            }
            
            try:
                status_text.info("Agents are collaborating... Please wait (30-90 seconds)")
                progress_bar.progress(30)
                
                final_state = app_graph.invoke(initial_state)
                
                progress_bar.progress(100)
                
                if final_state.get("status") == "error":
                    st.error(f"Error occurred: {final_state.get('error_message')}")
                else:
                    st.session_state.final_state = final_state
                    st.session_state.stage = "review"
                    st.rerun()
                    
            except Exception as e:
                st.error(f"System Error: {str(e)}")

# ========== STAGE: REVIEW ==========
elif st.session_state.stage == "review":
    state = st.session_state.final_state
    
    # Header metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Quality Score", state.get("quality_report", {}).get("quality_score", "N/A"))
    m2.metric("Revisions Used", state.get("revision_count", 0))
    m3.metric("Status", state.get("status", "").replace("_", " ").title())
    m4.metric("Session", state.get("session_id", "")[:8] + "...")
    
    st.divider()
    
    # Main content
    left, right = st.columns([3.2, 1.2])
    
    with left:
        st.subheader("📄 Final Requirements Document")
        st.markdown(state.get("final_document", "No document generated."))
    
    with right:
        st.subheader("Actions")
        
        st.download_button(
            label="📥 Download Markdown",
            data=state.get("final_document", ""),
            file_name=f"requirements_{state['session_id'][:8]}.md",
            mime="text/markdown",
            use_container_width=True
        )
        
        # Also offer JSON of full state
        st.download_button(
            label="📥 Download Full Session (JSON)",
            data=json.dumps(state, indent=2, default=str),
            file_name=f"session_{state['session_id'][:8]}.json",
            mime="application/json",
            use_container_width=True
        )
        
        st.divider()
        
        if st.button("✅ Approve & Finalize", type="primary", use_container_width=True):
            state["status"] = "completed"
            save_session(state)
            st.success("Document approved and saved successfully!")
        
        if st.button("🔄 Regenerate Everything", use_container_width=True):
            st.session_state.stage = "input"
            st.session_state.final_state = None
            st.rerun()
        
        st.divider()
        st.markdown("**Agent Collaboration Log**")
        with st.expander("View detailed agent messages", expanded=False):
            for msg in state.get("messages", []):
                st.markdown(f"**{msg['agent']}**")
                st.json(msg.get("output", {}))
                st.divider()

# Footer
st.markdown("---")
st.caption("Agentify v1.0 • Human-in-the-Loop Multi-Agent Requirements Engineering")