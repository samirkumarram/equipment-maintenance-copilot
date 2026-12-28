# Equipment Maintenance Copilot

A permission-aware AI assistant for equipment maintenance across two plants: PUNE and CHENNAI.

The application helps maintenance teams investigate equipment faults using approved maintenance documents, review asset history, check spare-part availability, and prepare work-order drafts for approval.

## 1. Main Features

- Retrieval-Augmented Generation (RAG) using maintenance manuals, troubleshooting guides and SOPs.
- Plant-level and role-based document access filtering before information reaches the language model.
- Grounded answers with likely causes, checks, safety warnings and document citations.
- Mock CMMS integration for asset history and spare-part availability.
- Work-order draft creation with supervisor approval.
- Additional plant-manager approval for parts requests exceeding ₹50,000.
- Audit events for work-order decisions.
- n8n notifications for pending work orders and escalation.
- Browser UI for maintenance questions, asset history, machine-image extraction and supervisor dashboard.

## 2. Architecture

```text
                  Maintenance User
                         |
                         v
                  FastAPI Browser UI
                         |
             +-----------+-----------+
             |                       |
             v                       v
       RAG Maintenance          Work-order Service
          Service                     |
             |                 +------+------+
             v                 |             |
       Access Filtering        v             v
             |              Mock CMMS    PostgreSQL
             v                 |
       Vector Retrieval         v
             |             Spare-part and
             v             Asset History
       Ollama LLM
             |
             v
       Grounded Answer

       Work-order Notifications
                 |
                 v
                n8n
```

### Main Technologies

| Component | Technology |
|---|---|
| Backend API and UI | FastAPI |
| Browser templates | Jinja2, HTMX |
| Language model | Ollama - qwen3.5:2b |
| Embedding model | Ollama - nomic-embed-text |
| Database | PostgreSQL 17 |
| Vector search | pgvector |
| CMMS | Mock FastAPI service |
| Automation | n8n |
| Python environment | Python 3.12+ and uv |
| Testing | pytest |
| Code quality | Ruff |

## 3. User Roles and Access

The application supports three maintenance roles:

| Role | Access |
|---|---|
| TECHNICIAN | General documents for the selected plant |
| CERTIFIED_ENGINEER | General and restricted documents for the selected plant |
| SUPERVISOR | General and restricted documents for the selected plant |

Document retrieval is filtered by plant and access permission before the LLM receives the retrieved content.

The browser UI provides plant and role selection for demonstration purposes. This is not production authentication.

## 4. Work-order Approval Rules

1. A maintenance work-order request is validated against asset and spare-part information.
2. The application creates a work-order draft.
3. A supervisor must approve or reject the request.
4. Requests with total parts cost above ₹50,000 require an additional plant-manager decision.
5. Rejection reasons and approval decisions are recorded.
6. Pending work-order notifications are sent through n8n.

A draft is not the same as an approved work order. Parts must not be ordered before the required approvals.

## 5. Project Structure

```text
equipment-maintenance-copilot/
├── agent/                  # Work-order orchestration and CMMS tools
├── api/                    # Main FastAPI application
├── cmms/                   # Mock CMMS API and synthetic data
├── data/
│   ├── documents/          # Synthetic maintenance documents
│   └── seed/               # Document ingestion manifest
├── database/               # Database models and session setup
├── docs/                   # Project documentation
├── integrations/           # External integration code
├── n8n/
│   └── workflows/          # n8n workflow export
├── rag/                    # Chunking, embeddings, retrieval and generation
├── static/                 # CSS and static assets
├── templates/              # Browser UI templates
├── tests/
│   └── golden_set/         # Golden evaluation cases
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## 6. Prerequisites

Install the following:

- Python 3.12 or newer
- uv
- Docker Engine and Docker Compose
- Ollama
- Git

Pull the required Ollama models:

```bash
ollama pull qwen3.5:2b
ollama pull nomic-embed-text
```

Start Ollama and keep it running.

## 7. Environment Configuration

Create the local environment file:

```bash
cp .env.example .env
```

Update `.env` with local development values.

Required configuration includes:

| Variable | Purpose |
|---|---|
| DATABASE_URL | PostgreSQL connection |
| OLLAMA_BASE_URL | Ollama service URL |
| CHAT_MODEL | Chat model name |
| EMBED_MODEL | Embedding model name |
| CMMS_BASE_URL | Mock CMMS API URL |
| N8N_WEBHOOK_URL | n8n work-order notification webhook |
| N8N_WEBHOOK_SECRET | Local webhook secret |

Keep `.env` private. Do not commit credentials or secrets.

## 8. Installation and Database Setup

From the repository root:

```bash
uv sync
```

Start PostgreSQL:

```bash
docker compose up -d db
```

Initialize the database schema:

```bash
uv run python -m database.init_db
```

Ingest the maintenance documents and generate embeddings:

```bash
uv run python -m rag.ingest
```

To refresh the chunks for the documents in the manifest:

```bash
uv run python -m rag.ingest --refresh
```

## 9. Running the Application

Open separate terminal sessions from the repository root.

### Terminal 1: Main API and Browser UI

```bash
uv run uvicorn api.main:app --reload --port 8000
```

Open:

http://localhost:8000

API documentation:

http://localhost:8000/docs

### Terminal 2: Mock CMMS API

```bash
uv run uvicorn cmms.main:app --reload --port 8001
```

### Health Checks

- Main API: http://localhost:8000/health
- Mock CMMS: http://localhost:8001/health

Ollama and n8n must also be running for their respective features.

## 10. Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Main API health |
| POST | `/api/maintenance/ask` | Ask a maintenance question |
| POST | `/api/maintenance/work-orders` | Create a work-order draft |
| POST | `/api/maintenance/work-orders/{work_order_id}/decision` | Supervisor decision |
| POST | `/api/maintenance/work-orders/{work_order_id}/plant-manager-decision` | Plant-manager decision |
| GET | `/api/maintenance/work-orders/{work_order_id}` | Retrieve work-order status |

### Browser UI

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Main browser interface |
| POST | `/ui/ask` | Submit a maintenance question |
| POST | `/ui/assets/history` | View asset history |
| POST | `/ui/images/extract` | Extract machine information from an image |
| GET | `/ui/supervisor/dashboard` | Supervisor dashboard |

## 11. Mock CMMS Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | CMMS health |
| GET | `/api/assets/{asset_id}/history?plant=PUNE` | Retrieve asset history |
| GET | `/api/spares/{part_no}?plant=PUNE` | Check spare-part stock and cost |

The CMMS uses synthetic demonstration data for two plants.

## 12. n8n Workflow

The workflow export is available at:

`n8n/workflows/Equipment Maintenance - Supervisor Notification.json`

Import this JSON file into n8n and configure the required email credentials and webhook secret.

The webhook configured in the application is:

`/webhook/maintenance-work-order-pending`

The workflow handles pending work-order notifications and escalation.

## 13. Golden Evaluation Set

The evaluation cases are stored in:

`tests/golden_set/golden_cases.json`

The dataset contains 17 cases covering:

- Maintenance knowledge questions.
- Restricted-document access checks.
- Questions not covered by the available documents.
- CMMS tool outcomes and work-order scenarios.

The file defines expected results. It is an evaluation dataset, not an automated evaluation runner.

## 14. Running Tests

Run the test suite:

```bash
uv run pytest
```

Run code-quality checks:

```bash
uv run ruff check .
```

## 15. Important Limitations

- This is a capstone demonstration using synthetic documents and CMMS data.
- Browser role selection is for demonstration and is not authentication.
- The plant-manager decision endpoint is a demonstration approval mechanism, not a production identity system.
- Dashboard metrics are limited by the available mock data.
- The application is not connected to a real industrial control system.
- Maintenance actions must follow the organization's approved safety procedures.

## 16. Data and Safety

The maintenance documents and CMMS records are synthetic.

The assistant provides information for maintenance investigation. It does not replace approved site procedures, qualified personnel, or formal safety authorization.

No consequential maintenance action or parts order should proceed without the required approval.