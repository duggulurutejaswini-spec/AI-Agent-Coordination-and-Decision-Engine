# AI Agent Coordination & Decision Engine 🏥🤖

> **Enterprise-grade Multi-Agent Collaboration, Decision Intelligence, and Workflow Automation Platform for Healthcare Ecosystems.**

[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-Framework-1C3C3C?style=for-the-badge&logo=chainlink&logoColor=white)](https://www.langchain.com/)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-GenAI-8E75B2?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![Flask](https://img.shields.io/badge/Flask-API%20%26%20Dashboard-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

---

## 📑 Executive Summary

Modern enterprises increasingly rely on AI-powered systems to automate business processes, analyze information, make recommendations, and coordinate tasks across multiple functional domains.

The **AI Agent Coordination & Decision Engine** coordinates specialized AI agents responsible for planning, clinical triaging, information retrieval, decision synthesis, appointment scheduling, longitudinal memory lookup, and automated notifications.

---

## 🏛️ System Architecture

```mermaid
graph TD
    Client["Client App / Web Dashboard / REST API"] --> Coord["Coordinator Agent (Master Orchestrator)"]
    
    subgraph Memory Stack
        SM["Shared Memory (Blackboard)"]
        STM["Short-Term Memory (Context)"]
        LTM["Long-Term Memory (SQLite History)"]
    end

    Coord <--> SM
    Coord <--> STM
    Coord <--> LTM

    subgraph Collaborative Agent Ecosystem
        Planner["Planning Agent (Workflow Synthesis)"]
        Decision["Decision Agent (Emergency Fast-Path)"]
        Analysis["Analysis Agent (Multi-Criteria Trade-offs)"]
        Research["Research Agent (Medical Knowledge)"]
        Doctor["Doctor Agent (Specialist Directory)"]
        Appt["Appointment Agent (Slot Verification & Booking)"]
        Notify["Notification Agent (Voucher & Alerts)"]
        History["History Agent (Longitudinal Query)"]
        Logger["Logging Agent (Audit & Telemetry)"]
    end

    Coord --> Planner
    Planner -.-> Decision
    Planner -.-> Analysis
    Planner -.-> Research
    Planner -.-> Doctor
    Planner -.-> Appt
    Planner -.-> Notify
    Planner -.-> History
    Coord --> Logger

    Logger --> DB[("Hospital SQLite Database")]
    Appt --> DB
    Doctor --> DB
    History --> DB
```

---

## 🤖 Specialized Agent Ecosystem Roster

| Agent Name | Business Role | Core Responsibilities |
| :--- | :--- | :--- |
| **CoordinatorAgent** | Master Orchestrator | Central dispatcher, manages multi-turn conversation states, shared memory, and fallback pipelines. |
| **PlanningAgent** | Workflow Deconstruction | Generates dynamic, minimal execution pipelines using LangChain prompt templates. |
| **DecisionAgent** | Emergency Clinical Triaging | Detects acute life-threatening symptoms and triggers the emergency fast-path. |
| **AnalysisAgent** | Multi-Criteria Decision Support | Evaluates symptom severity, ranks specialist matches, and synthesizes clinical trade-offs. |
| **ResearchAgent** | Medical Information Synthesis | Retrieves evidence-based causes and provides departmental recommendation rationale. |
| **DoctorAgent** | Specialist Matchmaker | Identifies and recommends doctors based on medical department and availability. |
| **AppointmentAgent** | Schedule & Conflict Resolver | Verifies date-specific slot availability, detects scheduling conflicts, and executes bookings. |
| **NotificationAgent** | Patient Communication | Generates appointment vouchers and dispatches email notifications. |
| **HistoryAgent** | Longitudinal Memory Retrieval | Retrieves past consultation histories and previous appointments by name or phone. |
| **LoggingAgent** | Audit Trail & Telemetry | Records every agent action, state transition, and execution latency in SQLite. |

---

## 🧠 Memory Stack Architecture

1. **Shared Memory (Blackboard Pattern)**: Fast in-memory key-value dictionary enabling zero-latency data sharing across agents in an execution pipeline (`query`, `department`, `doctor_id`, `patient_name`, `pending_booking`).
2. **Short-Term Memory**: Conversation buffer holding recent dialogue turns for natural multi-turn back-and-forth interactions.
3. **Long-Term Memory**: Persistent SQLite tables (`appointments`, `patients`, `doctors`, `logs`) enabling patient history recall across sessions.

---

## 🚀 Modules & Milestones Accomplishment Matrix

- [x] **Milestone 1 / Module 1: Agent Environment Setup & Foundations**
  - Configured LangChain + Google Gemini Generative AI bridge.
  - Developed foundational agents with prompt engineering and deterministic fallback logic.
  - Validated foundational workflows and environment dependencies.

- [x] **Milestone 2 / Module 2: Tool Integration & Intelligent Action Execution**
  - Developed enterprise tools (`doctor_tools`, `appointment_tools`, `history_tools`, `notification_tools`).
  - Implemented intelligent tool selection (LLM-based + fast local heuristic rules).
  - Built comprehensive tool testing suites with exception handling.

- [x] **Milestone 3 / Module 3: Agent Coordination & Memory Management**
  - Implemented full multi-agent collaborative roster with distinct business roles.
  - Built Shared, Short-Term, and Long-Term memory systems.
  - Implemented multi-turn state management (waiting for name, phone, slot time, alternative choice).

- [x] **Milestone 4 / Module 4: Workflow Automation & Decision Intelligence**
  - Implemented dynamic workflow orchestration and chaining.
  - Built `WorkflowEvaluator` measuring latency, decision quality, and collaboration scores.
  - Created automated benchmarking runner (`evaluate_workflows.py`).

- [x] **Milestone 4 / Module 5: Enterprise REST API, Modern Dashboard & Cloud Deployment**
  - Developed full suite of 12+ REST API endpoints (`/api/workflow/execute`, `/api/agents`, `/api/health`, `/api/tools/execute`, `/api/doctors`, `/api/slots`, `/api/appointments/book`, `/api/logs`, `/api/analytics/metrics`).
  - Built Interactive API Explorer (`/api/docs`).
  - Upgraded Dashboard (`/dashboard`) with live agent flow visualizer and Chart.js analytics.
  - Created production Dockerfile, `docker-compose.yml`, Azure, AWS, GCP configs, and GitHub Actions CI/CD.

---

## 📡 Enterprise REST API Reference

| Method | Endpoint | Description | Sample Payload / Params |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Healthcheck & system version | None |
| `GET` | `/api/agents` | Catalog of all 10 registered agents | None |
| `GET` | `/api/agents/status` | Live shared memory & conversation state | None |
| `POST` | `/api/workflow/execute` | End-to-end multi-agent execution | `{"query": "I need a cardiologist tomorrow"}` |
| `POST` | `/api/tools/execute` | Direct tool invocation | `{"tool": "DOCTOR_SEARCH", "query": "Cardiology"}` |
| `GET` | `/api/doctors` | List all specialists | None |
| `GET` | `/api/doctors/<id>` | Single doctor profile | None |
| `GET` | `/api/slots/<id>` | Available slots for doctor by date | `?date=2026-08-25` |
| `POST` | `/api/appointments/book` | Structured appointment booking | `{"patient_name": "...", "phone": "...", "doctor_id": 1, "date": "...", "slot_time": "..."}` |
| `GET` | `/api/history` | Longitudinal patient history | `?phone=9876543210` or `?name=Ramesh` |
| `GET` | `/api/logs` | Filterable system audit logs | `?agent=Coordinator&limit=20` |
| `GET` | `/api/analytics/metrics` | Real-time KPI metrics for dashboard | None |
| `GET` | `/api/workflow/evaluate` | Quantitative workflow benchmarks | None |

---

## 💻 Local Setup & Execution

### 1. Prerequisites
- Python 3.10+ (Recommended: Python 3.11)
- Google Gemini API Key

### 2. Environment Configuration
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
EMAIL_USER=your_email@gmail.com
EMAIL_PASS=your_app_password
```

### 3. Install Dependencies
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Initialize Database
```bash
python init_db.py
```

### 5. Run the Application
```bash
python app.py
```
Open your browser at:
- **Home**: `http://localhost:5000/`
- **Dashboard**: `http://localhost:5000/dashboard`
- **AI Assistant**: `http://localhost:5000/chat`
- **Appointments**: `http://localhost:5000/appointments`
- **REST API Explorer**: `http://localhost:5000/api/docs`

---

## 🧪 Test & Benchmark Suite

### Run Unit Tests
```bash
python -m unittest test_workflow_automation.py test_api_endpoints.py
```

### Run Workflow Automation & Decision Benchmark
```bash
python evaluate_workflows.py
```

### Run Performance & Concurrency Load Test
```bash
python test_performance_and_load.py
```

---

## 🐳 Cloud Deployment & DevOps

### Docker Deployment
```bash
docker build -t ai-healthcare-engine:latest .
docker run -p 5000:5000 --env-file .env ai-healthcare-engine:latest
```

### Docker Compose
```bash
docker-compose up -d --build
```

### Cloud Platforms:
- **Azure App Service**: Use `deploy/azure-app-service.json`
- **AWS ECS (Fargate)**: Use `deploy/aws-task-definition.json`
- **Google Cloud Run**: Use `deploy/gcp-cloud-run.yaml`
- **Render / Railway**: Auto-detected via `Procfile` and `runtime.txt`
