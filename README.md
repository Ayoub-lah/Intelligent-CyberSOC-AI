# Intelligent CyberSOC AI

## Project Overview

Intelligent CyberSOC AI is an AI-powered Security Operations
Center (SOC) assistant designed to support cybersecurity
analysts in alert analysis, incident investigation,
threat intelligence enrichment, and controlled response.

The project combines Small Language Models (SLMs),
Hybrid RAG, Knowledge Graphs, Agentic AI, LLM Security,
and LLMOps.

## Objectives

- Intelligent SOC alert analysis
- Automated alert triage
- Incident investigation and correlation
- Indicators of Compromise (IOC) extraction
- MITRE ATT&CK mapping
- Hybrid RAG for cybersecurity knowledge retrieval
- Knowledge Graph-based investigation
- Multi-agent SOC orchestration
- Human-approved incident response
- LLM security and monitoring
- SLM benchmarking and inference optimization

## Planned Architecture

```mermaid
flowchart TD
    A[SOC Alerts and Security Logs] --> B[FastAPI Backend]
    B --> C[LangGraph Multi-Agent System]
    C --> D[SLM Engine - Qwen and Phi]
    C --> E[Vector RAG]
    C --> F[Neo4j Knowledge Graph]
    D --> G[Security Validation]
    E --> G
    F --> G
    G --> H[Incident Analysis]
    H --> I[Human Approval]
    I --> J[Controlled Sandbox Response]
    K[LLMOps and Audit] -.-> C
    K -.-> D
    K -.-> J
    H --> L[React SOC Dashboard]
    L --> I
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript, Tailwind CSS |
| Small Language Models | Qwen, Phi |
| Local Inference | Ollama |
| Optimized Inference | vLLM |
| Vector Database | ChromaDB |
| Knowledge Graph | Neo4j |
| Agent Orchestration | LangGraph |
| SIEM | Wazuh |
| IDS | Suricata |
| LLMOps | MLflow, Langfuse |
| Testing | Pytest |
| Deployment | Docker |

## Project Structure

```text
Intelligent-CyberSOC-AI/
├── backend/
├── frontend/
├── data/
├── experiments/
├── llmops/
├── sandbox/
├── tests/
├── notebooks/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## Installation

### Prerequisites

- Python 3.11
- Git

### Clone the repository

```bash
git clone https://github.com/Ayoub-lah/Intelligent-CyberSOC-AI.git
cd Intelligent-CyberSOC-AI
```

### Create a virtual environment

```bash
py -3.11 -m venv .venv
source .venv/Scripts/activate
```

### Install dependencies

```bash
python -m pip install -r requirements-lock.txt
```

### Configure environment variables

```bash
cp .env.example .env
```

### Start the backend

```bash
python -m uvicorn backend.app.main:app --reload
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /api/v1/health | Backend health check |
| GET | /docs | Swagger documentation |

## Testing

```bash
python -m pytest tests/ -v
```

Initial backend validation: 2 tests passed.

## Security Principles

The planned system follows these security principles:

- Least privilege
- Human-in-the-loop approval
- Controlled sandbox execution
- Prompt injection mitigation
- Structured output validation
- Sensitive data protection
- Auditability and traceability

## Project Roadmap

- [x] Project initialization
- [x] Backend architecture
- [x] Environment configuration
- [x] Initial automated tests
- [ ] SOC dataset preparation
- [ ] SLM integration and benchmarking
- [ ] Vector RAG
- [ ] Knowledge Graph
- [ ] Hybrid RAG
- [ ] Multi-agent SOC workflow
- [ ] LLM Security
- [ ] Controlled response automation
- [ ] React SOC dashboard
- [ ] LLMOps and experimental evaluation
- [ ] Final documentation and demonstration

## Academic Context

Master - IT Security and Big Data
Faculty of Sciences and Technologies of Tangier
Academic Year 2026-2027

## Project Status

Under active development.