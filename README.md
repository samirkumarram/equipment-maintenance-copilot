# Equipment Maintenance Copilot

Equipment Maintenance Copilot helps maintenance teams in Pune and Chennai investigate faults, review equipment history and request approval for work orders. This capstone runs locally with synthetic manuals, standard operating procedures (SOPs) and a mock computerized maintenance management system (CMMS).

## 1. Main Features

| Task | Where to start | What the application does |
|---|---|---|
| Investigate a fault | Browser or REST API | Searches permitted documents and returns possible causes, checks, available warnings and references, or `NOT_FOUND`. |
| Review an asset | Browser | Retrieves service history and open orders and highlights repeated faults. |
| Read a machine photo | Browser | Extracts the model, fault code, confidence and explanation from a JPEG, PNG or WebP image up to 10 MB. |
| Review plant activity | Supervisor dashboard | Summarizes fault frequencies from the selected plant’s mock asset records. |
| Request parts and approval | Swagger UI or REST API | Validates stock, calculates cost, saves a draft and records human decisions. |
| Notify supervisors | n8n | Sends email and checks whether a critical order still needs approval. |

The browser shows loading indicators during requests and displays document titles and section labels above the answer.

## 2. Architecture

### Application services

```mermaid
flowchart TD
    UI["Browser · Jinja2 and HTMX"] --> API["FastAPI · 8000"]
    Client["Swagger UI or REST client"] --> API
    API --> RAG["Maintenance questions"]
    API --> Photo["Image extraction"]
    API --> History["Asset history"]
    API --> Orders["Work orders and approvals"]
    API --> Dashboard["Supervisor dashboard"]
    RAG --> Ollama["Ollama · 11434"]
    Photo --> Ollama
    RAG --> DB[("PostgreSQL 17 and pgvector · 5432")]
    Orders --> DB
    History --> CMMS["Mock CMMS API · 8001"]
    Orders -->|Asset and stock checks| CMMS
    CMMS --> Data["Synthetic records in cmms/data.py"]
    Dashboard --> Data
    Orders -->|After saving a draft| Notify["n8n · 5678"]
    Notify -->|Read status| API
    Notify --> Mail["SMTP email"]
```

FastAPI serves the browser and JSON endpoints. The dashboard reads mock data directly. The asset history and work-order services call the separate CMMS API. Only the database runs under the supplied Docker Compose configuration.

### Document ingestion and question answering

```mermaid
flowchart TD
    Docs["Markdown files and JSON manifest"] --> Split["80-word chunks with 15-word overlap"]
    Split --> Embed["nomic-embed-text · 768 dimensions"]
    Embed --> Store[("Documents and chunk vectors")]
    Q["Question, plant, role and certification"] --> Access{"Explicit restricted request denied?"}
    Access -->|Yes| Missing["NOT_FOUND"]
    Access -->|No| Query["Embed question with nomic-embed-text"]
    Query --> Search["Filter by plant, permission and requested equipment"]
    Store --> Search
    Search --> Rank["Rank by cosine distance · up to 3 chunks"]
    Rank -->|No matches| Missing
    Rank -->|Matches| LLM["qwen3.5:2b extracts JSON"]
    LLM --> Validate["Validate fields with Pydantic"]
    Validate -->|Missing cause, check or reference| Missing
    Validate -->|Evidence present| Resolve["Validate indices and resolve citations"]
    Resolve --> Answer["ANSWERED with sources and extracted warnings"]
```

For a single recognized fault code, retrieval first checks document titles and section labels. If no matching rows exist, it searches chunk text for that code. Plant and access filters apply before the model sees any excerpt.

Python assigns the answer status. It maps one-based references to document titles and section labels, removes duplicate citations and extracts warnings from retrieved text. Invalid output gets one retry. A second validation failure raises an error. A valid reference identifies a retrieved passage but cannot guarantee that every generated claim is accurate.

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
| CERTIFIED_ENGINEER | General documents for the selected plant. Restricted documents require is_certified=true |
| SUPERVISOR | General and restricted documents for the selected plant |

Document retrieval is filtered by plant and access permission before the LLM receives the retrieved content.

The browser sets certification when the user selects Certified Engineer. API callers supply their own user context. The plant manager acts through a separate decision endpoint. The demo does not authenticate these identities.

## 4. Work-order Approval Rules

The service checks that the asset and each requested part belong to the selected plant. Part numbers must be unique, quantities positive and stock sufficient. Total parts cost equals the sum of each unit cost multiplied by its requested quantity.

```mermaid
flowchart TD
    Request["Create work order"] --> Check{"Valid asset, parts and stock?"}
    Check -->|No| Error["Return validation error"]
    Check -->|Yes| Pending["PENDING_SUPERVISOR"]
    Pending --> Supervisor{"Supervisor decision"}
    Supervisor -->|Reject| Rejected["REJECTED"]
    Supervisor -->|Approve| Cost{"Parts cost above ₹50,000?"}
    Cost -->|No| Approved["APPROVED"]
    Cost -->|Yes| Manager["PENDING_PLANT_MANAGER"]
    Manager --> Decision{"Plant manager decision"}
    Decision -->|Approve| Approved
    Decision -->|Reject| Rejected
```

The creation response includes `draft.status` set to `PENDING_APPROVAL` and `database_status` set to `PENDING_SUPERVISOR`. Use the status endpoint for subsequent decisions. Exactly ₹50,000 requires supervisor approval only. Both approval levels require a reason for rejection.

PostgreSQL stores orders, line items, approval decisions and audit events. The demo does not place purchase orders or execute repairs.

## 5. Project Structure

```text
equipment-maintenance-copilot/
├── agent/                  # Approvals, CMMS tools and image extraction
├── api/                    # Main FastAPI application
├── cmms/                   # Mock CMMS API and synthetic data
├── data/
│   ├── documents/          # Synthetic maintenance documents
│   └── seed/               # Document ingestion manifest
├── database/               # Database models and session setup
├── integrations/           # External integration code
├── n8n/
│   └── workflows/          # n8n workflow export
├── rag/                    # Chunking, embeddings, retrieval and generation
├── static/                 # CSS and static assets
├── templates/              # Browser UI templates
├── tests/
│   ├── unit/               # Unit tests
│   ├── integration/        # Database and retrieval tests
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

For email notifications, configure n8n and an SMTP account.

Start Ollama first. If the service is not already running, run `ollama serve` in a separate terminal. Then pull the models.

```bash
ollama pull qwen3.5:2b
ollama pull nomic-embed-text
```

Use `ollama list` to confirm both models are installed.

## 7. Environment Configuration

Create the local environment file:

```bash
cp -n .env.example .env
```

Update `.env` with local development values.

Required configuration includes:

| Variable | Purpose |
|---|---|
| POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD | Database name and credentials used by Docker Compose |
| DATABASE_URL | SQLAlchemy connection URL. Match the Compose credentials and local port 5432. |
| OLLAMA_BASE_URL | Ollama service URL |
| CHAT_MODEL | Chat model name |
| EMBED_MODEL | Embedding model name |
| CMMS_BASE_URL | Mock CMMS API URL |
| N8N_WEBHOOK_URL | n8n work-order notification webhook |
| N8N_WEBHOOK_SECRET | Required by application settings. The current HTTP client does not transmit it. |

Keep `.env` private. Do not commit credentials or secrets.

## 8. Installation and Database Setup

From the repository root:

```bash
uv sync
```

Start PostgreSQL:

```bash
docker compose up -d db
docker compose ps db
```

Wait for the database to report `healthy`, then initialize the schema.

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
| GET | `/ui/assets/history` | View asset history |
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

1. Import [Equipment Maintenance - Supervisor Notification.json](n8n/workflows/Equipment%20Maintenance%20-%20Supervisor%20Notification.json) into n8n.
2. Configure SMTP credentials and review the recipients in both email nodes before creating a demo order.
3. Update the HTTP Request node to use a FastAPI address reachable from n8n. The export uses `172.19.0.1:8000`, which depends on the original Docker network. Verify that the node receives the work-order ID from the webhook.
4. Activate the workflow and set `N8N_WEBHOOK_URL` to the production webhook URL. The local example uses `http://localhost:5678/webhook/maintenance-work-order-pending`. Restart FastAPI after changing settings.

The service saves the order before sending the webhook. A failed webhook request is logged and leaves the order saved. The workflow sends an initial email, waits two minutes, then reads the order status. It sends an escalation email only if priority is `CRITICAL` and the order is still awaiting either approval.

FastAPI handles the decisions. The current webhook client posts JSON without a secret header. Keep the demo local and configure authentication on both sides before exposing the integration.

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

### Quick browser check

Open [the copilot](http://localhost:8000), select **Pune** and **Technician**, then click **Apply Configuration**.

| Input | Expected behavior |
|---|---|
| What are the possible causes and initial checks for FX-200 fault E-41? | Look for the Filler FX-200 Troubleshooting Guide and the E-41 section label. |
| Show me the restricted FX-200 maintenance access SOP and its authorization procedure. | `NOT_FOUND` with no restricted excerpts. |
| What exact PLC firmware version must be installed on the FX-200? | `NOT_FOUND` because the training documents do not specify a version. |
| Enter `PUNE-FILLER-02` in Asset History | The history highlights E-41 as a recurring fault. |

Run the database-backed tests after initialization and ingestion. Passing pytest does not establish live Ollama answer accuracy. Check the cited source and the content of each answer separately.

## 15. Important Limitations

- The E-42 guide compares two faults. The model can attribute E-41 details to E-42 even when it cites the correct guide.
- Section labels come from the ingestion manifest and may differ from the exact Markdown heading of a retrieved passage.
- The demo status endpoint looks up an order by ID without caller or plant verification. Add authenticated identity and server-side authorization before deployment.

- This is a capstone demonstration using synthetic documents and CMMS data.
- Browser role selection is for demonstration and is not authentication.
- The plant-manager decision endpoint is a demonstration approval mechanism, not a production identity system.
- The dashboard lacks repair-duration data for mean time to repair and does not store unanswered questions.
- The application is not connected to a real industrial control system.
- Maintenance actions must follow the organization's approved safety procedures.

## 16. Data and Safety

The maintenance documents and CMMS records are synthetic.

The assistant provides information for maintenance investigation. It does not replace approved site procedures, qualified personnel, or formal safety authorization.

No consequential maintenance action or parts order should proceed without the required approval.
