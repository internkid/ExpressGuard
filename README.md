# Express-Guard

> A defensive email-security platform for phishing and Business Email Compromise (BEC) detection, email forensics, behavioral sender anomaly detection, and auditable reporting.

**Security scope:** Express-Guard is designed strictly as a defensive security tool, not an offensive exploit framework.

## Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Architecture](#architecture)
- [Security Design](#security-design)
- [Getting Started](#getting-started)
- [API Overview](#api-overview)
- [Testing with the Sample Email](#testing-with-the-sample-email)
- [Documentation](#documentation)

## Features

| Area | Capabilities |
| --- | --- |
| Email ingestion | RFC 822 `.eml` parsing, MIME traversal, URL extraction, attachment hashing, `Received` hop reconstruction |
| Threat detection | SPF/DKIM/DMARC checks, sender verification, lookalike detection, URL intelligence, active-content and double-extension checks, BEC body patterns |
| Behavioral analysis | Per-user sender baselines using sentence embeddings and cosine similarity |
| Scoring | Weighted findings aggregated into a risk score and risk band |
| Forensics | Event timeline, audit events, PDF and TXT reports |

## Technology Stack

| Component | Technology |
| --- | --- |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Alembic |
| Database | PostgreSQL 17 |
| Frontend | React 19, Vite, Tailwind CSS |
| Machine learning | Hugging Face `sentence-transformers` (CPU-first) |
| Forensic reports | ReportLab |

## Architecture

### System Overview

```mermaid
flowchart TD
    Client[Client request] --> API[FastAPI application]
    API --> Ingest[Email ingestion and parsing]
    Ingest --> Analysis[Rule-based forensic analysis]
    Analysis --> Behavior[Behavioral sender analysis]
    Analysis --> Store[SQLAlchemy models and PostgreSQL]
    Behavior --> Store
    Analysis --> Reports[PDF and TXT forensic reports]
```

### Analysis Pipeline

```mermaid
flowchart TD
    Upload[EML upload through HTTP endpoint] --> Parse[Parse RFC 822 message]
    Parse --> Extract[Extract headers, MIME parts, URLs, attachments and Received hops]
    Extract --> Dedupe[Per-user SHA-256 deduplication]
    Dedupe -->|Existing record| Return[Return existing analysis]
    Dedupe -->|New message| Rules[Rule evaluation]
    Rules --> Behavior[Behavioral sender analysis]
    Rules --> Score[Risk scoring]
    Behavior --> Score
    Score --> Timeline[Generate timeline events]
    Timeline --> Persist[Transactional persistence]
    Persist --> Database[(PostgreSQL)]
```

### Project Layout

| Path | Responsibility |
| --- | --- |
| `backend/app/api/` | HTTP routers |
| `backend/app/core/` | Configuration, database sessions, security, rate limiting |
| `backend/app/models/` | SQLAlchemy ORM models |
| `backend/app/services/` | Ingestion, rules, analysis, and behavioral services |
| `backend/alembic/` | Database migrations |
| `frontend/` | React single-page application |

## Security Design

- **Password storage:** Argon2 hashing.
- **Authentication:** JWT bearer tokens signed with HS256.
- **Tenant isolation:** analyses and sender profiles are scoped to their owner.
- **Rate limiting:** login and registration are limited to 5 requests per minute.
- **Log redaction:** bearer tokens, passwords, secrets, and email bodies are filtered from logs.
- **Fault isolation:** a failing detection rule is recorded as an audit event and does not stop the analysis.

## Getting Started

### Prerequisites

- Python 3.12
- Node.js and npm
- Docker with Docker Compose

The commands below use Windows PowerShell.

### 1. Configure the Environment

Create a `.env` file in the project root. Never commit this file.

```env
POSTGRES_PASSWORD=<your-database-password>
DATABASE_URL=postgresql+psycopg://<username>:<your-database-password>@localhost:5432/express_guard
JWT_SECRET_KEY=<a-long-random-secret>
CORS_ORIGINS=http://localhost:5173
```

### 2. Start PostgreSQL

```powershell
docker compose up -d postgres
```

### 3. Install the Backend and Apply Migrations

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
alembic -c backend\alembic.ini upgrade head
```

### 4. Run the Backend

```powershell
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

Check that it is running:

```powershell
curl.exe http://127.0.0.1:8000/health
```

### 5. Run the Frontend

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

## API Overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/users/` | Register a user |
| `POST` | `/api/auth/login` | Obtain an access token |
| `GET` | `/api/auth/me` | Get the current user |
| `POST` | `/api/ingestion/eml` | Upload an email for analysis |
| `GET` | `/health` | Health check |

## Testing with the Sample Email

`bec_test_v2.eml` is a synthetic test fixture that simulates executive spoofing: failed email authentication, an urgent wire-transfer request, and an attachment with a double extension. Upload it to see how the detection rules respond.

## Documentation

See [Architecture and Implementation Details](docs/ARCHITECTURE.md) for the data model, parsing limits, behavioral analysis, and migration history.
