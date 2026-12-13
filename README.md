<div align="center">

# 🤖 Agentify

### Multi-Agent Requirements Engineering System

*Transforms informal, high-level requirements into professional, testable requirements documents — through a collaborative pipeline of specialized AI agents with Human-in-the-Loop validation.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-16A34A?style=for-the-badge)
![Gemini](https://img.shields.io/badge/Gemini_2.5_Flash-LLM-886FBF?style=for-the-badge&logo=googlegemini&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**Research prototype** based on the HARE-SM framework from *"Towards Human-AI Synergy in Requirements Engineering"* [[arXiv:2510.25016](https://arxiv.org/abs/2510.25016)]

</div>

---

## 📌 Overview

Traditional Requirements Engineering is labor-intensive and error-prone. **Agentify** demonstrates a multi-agent AI system where six specialized agents collaborate to convert a single informal requirement statement into a complete, professional **Requirements Document** — while keeping the human in control at the final validation stage.

The system follows the **Human-AI Synergy** principle: AI agents handle the heavy lifting (analysis, decomposition, specification, quality checking), and the human performs final approval, editing, or regeneration.

### ✨ Key Features

- 🧠 **6 specialized agents** with strict JSON-structured outputs
- 🔄 **Quality-driven revision loop** — max 2 automatic iterations
- 📄 **Standard Requirements Document** output (User Stories + Given-When-Then ACs + NFRs + Open Issues)
- 👤 **Human-in-the-Loop** review: Approve / Edit / Regenerate / Feedback
- 🧾 **Research-friendly logging** — every agent message and artifact saved per session
- ⚡ **Live progress UI** built with Streamlit
- 🕸️ **Stateful orchestration** via LangGraph (typed shared state + conditional edges)

---

## 🏗️ Architecture

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryTextColor": "#0F172A", "lineColor": "#64748B", "edgeLabelBackground": "#FFFFFF", "fontFamily": "Segoe UI, Arial, sans-serif", "fontSize": "14px"}}}%%
flowchart TD
    classDef human  fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#3E2723
    classDef agent  fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1
    classDef gate   fill:#FCE4EC,stroke:#C62828,stroke-width:2px,color:#880E4F
    classDef loop   fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C
    classDef output fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20

    subgraph ORCH ["🧠 Orchestrator — LangGraph Control Layer"]
        direction TB
        RA[🔍 Requirement Analyst<br/>Agent]:::agent
        US[📝 User Story<br/>Agent]:::agent
        AC[✅ Acceptance Criteria<br/>Agent]:::agent
        QA{🛡️ Quality & Consistency<br/>Agent}:::gate
        DOC[📚 Documentation<br/>Agent]:::output
    end

    U([👤 User<br/>High-Level Requirement]):::human
    REV[🔁 Revision Loop<br/>max 2 rounds]:::loop
    HR([👤 Human Review<br/>Approve · Edit · Regenerate · Feedback]):::human

    U --> RA --> US --> AC --> QA
    QA -->|"✅ Ready for documentation"| DOC
    QA -->|"⚠️ Needs revision · count < 2"| REV
    REV -->|"rework stories + ACs"| US
    DOC --> HR

    style ORCH fill:#0F172A,stroke:#475569,stroke-width:1.5px,color:#CBD5E1
```

---

## 👥 Agent Roles

| # | Agent | Responsibility | Output Artifact |
|---|-------|----------------|-----------------|
| 1 | **Orchestrator** | Controls workflow, routes tasks, manages revision loops (max 2), enforces state transitions | Routing decisions + logs |
| 2 | **Requirement Analyst** | Analyzes informal input; identifies ambiguities, stakeholders, assumptions, open questions | Clarified requirement (JSON) |
| 3 | **User Story Agent** | Generates INVEST-compliant user stories with IDs and priorities | `US-01, US-02…` (JSON) |
| 4 | **Acceptance Criteria Agent** | Writes testable Given-When-Then criteria per story, incl. edge cases | `AC-xx-x` map (JSON) |
| 5 | **Quality & Consistency Agent** | Scores completeness, consistency, ambiguity, testability; flags issues by severity | Quality report + recommendation |
| 6 | **Documentation Agent** | Compiles all artifacts into a professional Markdown Requirements Document | Final RE Document |

---

## ⚙️ How It Works

1. **Input** — User enters a high-level requirement in natural language.
2. **Analysis** — Requirement Analyst clarifies it and lists assumptions/ambiguities.
3. **Decomposition** — User Story Agent produces prioritized user stories.
4. **Specification** — Acceptance Criteria Agent attaches Given-When-Then ACs to every story.
5. **Quality Gate** — Quality Agent evaluates the artifact set:
   - `Ready for documentation` → proceed.
   - `Needs revision` and `revision_count < 2` → loop back to story generation.
   - `revision_count == 2` → force documentation; remaining issues are recorded in the **Open Issues** section.
6. **Documentation** — Final Requirements Document is generated.
7. **Human Review** — User approves, edits, regenerates, or downloads (Markdown / full session JSON).

---

## 🧰 Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| LLM | **Gemini 2.5 Flash** | Used in the reference study; fast, reliable JSON output |
| Orchestration | **LangGraph** | Stateful graphs with conditional edges — ideal for revision loops |
| Frontend | **Streamlit** | Rapid, clean desktop-first UI for prototype + demos |
| State | **TypedDict + Annotated reducers** | Shared, typed state across all agent nodes |
| Logging | **JSON session files** | Reproducible, research-friendly audit trail |

---

## 📂 Project Structure

```
agentify/
├── app.py                  # Streamlit entry point (3-stage UI)
├── config.py               # Model name, API key, limits
├── state.py                # LangGraph shared state schema
├── requirements.txt
├── .env.example            # Copy → .env (never commit .env)
├── agents/
│   └── prompts.py          # System prompts for all 6 agents
├── workflow/
│   └── graph.py            # LangGraph nodes, edges, revision loop
├── utils/
│   ├── llm.py              # Gemini wrapper (google-genai SDK)
│   └── logger.py           # Session persistence
└── data/
    └── sessions/           # Saved runs (gitignored)
```

---

## 🚀 Getting Started

### Prerequisites

- Python **3.10+**
- A **Gemini API key** — get one free at [Google AI Studio](https://aistudio.google.com/apikey)
- Git

### 1. Clone the repository

```bash
git clone https://github.com/sureshbarach2001/agentify.git
cd agentify
```

### 2. Create and activate a virtual environment

<table>
<tr><th>Platform</th><th>Command</th></tr>
<tr><td><b>Windows (PowerShell)</b></td><td>

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
</td></tr>
<tr><td><b>macOS / Linux</b></td><td>

```bash
python3 -m venv .venv
source .venv/bin/activate
```
</td></tr>
</table>

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

```bash
# Windows
copy .env.example .env
# macOS/Linux
cp .env.example .env
```

Open `.env` and set:

```env
GEMINI_API_KEY=your_actual_key_here
```

> 🔒 `.env` is gitignored. **Never commit it.**

### 5. Run

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**.

---

## 🖥️ Usage Walkthrough

| Stage | What you do | What happens |
|-------|-------------|--------------|
| **1 — Input** | Paste a high-level requirement, click **🚀 Start Agents** | All 6 agents run; progress shown live |
| **2 — Review** | Read the generated document; check Quality Score & revision count | Metrics panel + full Markdown render |
| **3 — Actions** | ✅ Approve · 🔄 Regenerate · 📥 Download Markdown / JSON | Session saved to `data/sessions/` |

### Example input

> *"I need a system where farmers can check crop prices daily, get weather alerts, and sell produce directly to buyers."*

---

## 🔧 Configuration

Edit `config.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `MODEL_NAME` | `gemini-2.5-flash` | Active LLM |
| `MAX_REVISIONS` | `2` | Quality-loop cap |
| `TEMPERATURE` | `0.25` | Low temp for deterministic, structured output |
| `DATA_DIR` | `data/sessions` | Session log location |

---

## 🩺 Troubleshooting

| Symptom | Fix |
|---------|-----|
| `GEMINI_API_KEY not found` | `.env` missing or not named exactly `.env` at project root |
| `429 / rate limit` | Gemini free-tier limit reached — wait or use a paid key |
| `ModuleNotFoundError` | venv not activated — check for `(.venv)` prefix in prompt |
| Port 8501 busy | `streamlit run app.py --server.port 8502` |
| Invalid JSON from model | Already handled via fence-stripping; retry or lower temperature |

---

## 🗺️ Roadmap

- [ ] Smart revision routing (send issues back to the *specific* failing agent)
- [ ] Section-level regeneration (re-run only User Stories / only ACs)
- [ ] PDF export of the final document
- [ ] Human feedback injection into the graph (`human_feedback` field is already in state)
- [ ] Evaluation harness (quality-score comparison across models, as in the reference paper)
- [ ] Multi-model support (gpt-4o-mini / LLaMA-3.3 behind a config switch)

---

## 📚 Citation

This prototype implements the framework described in:

```bibtex
@article{abbasi2025towards,
  title   = {Towards Human-AI Synergy in Requirements Engineering:
             A Framework and Preliminary Study},
  author  = {Abbasi, Mateen Ahmed and others},
  journal = {arXiv preprint arXiv:2510.25016},
  year    = {2025}
}
```

---

## 📄 License

Distributed under the **MIT License**. See [LICENSE](LICENSE) for details.

---

## 👨‍💻 Author

**Suresh Kumar**
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat&logo=github&logoColor=white)](https://github.com/sureshbarach2001)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://linkedin.com/in/sureshkumarbarach)

---

<div align="center">

**Agentify v1.0** — *AI does the drafting. The human makes the call.*

</div>