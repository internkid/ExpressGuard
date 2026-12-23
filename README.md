# 1-Overview

# Overview
Relevant source files
- [.gitignore](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore)
- [CLAUDE.md](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1)

## Purpose and Scope

Express-Guard is a defensive email-security platform engineered for phishing and Business Email Compromise (BEC) detection, advanced header and attachment forensics, behavioral sender anomaly detection, and auditable forensic reporting [CLAUDE.md1-6](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L1-L6) It is designed strictly as a defensive security tool rather than an offensive exploit framework [CLAUDE.md1-6](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L1-L6)

The platform relies on a decoupled architecture comprising a high-performance Python 3.12 asynchronous backend powered by FastAPI and SQLAlchemy 2 [CLAUDE.md7-10](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L7-L10) a PostgreSQL 17 relational database store [CLAUDE.md36](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L36-L36) a CPU-first machine learning pipeline utilizing Hugging Face `sentence-transformers`[CLAUDE.md13](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L13-L13) and a responsive React 19 single-page application frontend [CLAUDE.md7-9](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L7-L9)

---

## System Topology & Architecture

The system coordinates raw RFC 822 email ingestion, rule-based forensics, machine learning embedding analysis, and report generation across modular Python packages. Incoming `.eml` artifacts are ingested through HTTP endpoints, parsed into normalized relational structures, evaluated against a catalog of security rules, and scored for behavioral anomalies.

[Flowchart Diagram]

*Figure 1: High-level Express-Guard system topology mapping client requests through the FastAPI application entrypoint to core ingestion, analysis, and persistence services.*

Sources: `CLAUDE.md:7-37`, `backend/app/main.py`

---

## Core Subsystems

Express-Guard organizes its backend capabilities into specialized operational boundaries, ensuring fault isolation between rule execution, machine learning inference, and database transactions:

- **Ingestion & Parsing (`backend/app/services/ingestion/`)**: Handles raw RFC 822 message decoding, MIME part traversal, attachment hashing, URL extraction, and `Received` hop path reconstruction [CLAUDE.md39-55](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L39-L55)
- **Analysis & Rules (`backend/app/services/analysis/`)**: Implements fault-isolated rule evaluation, risk-band scoring, timeline event generation, and ReportLab-backed PDF/TXT forensic report compilation [CLAUDE.md44-110](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L44-L110)
- **Behavioral AI/ML (`backend/app/services/behavior/`)**: Manages CPU-first `sentence-transformers` inference (`custom_minilm_v1` with `all-MiniLM-L6-v2` fallback), Exponential Moving Average (EMA) sender centroid tracking, and cosine similarity deviation detection [CLAUDE.md75-100](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L75-L100)
- **Persistence & Migrations (`backend/` & `alembic/`)**: Utilizes SQLAlchemy 2 ORM models governed by Alembic schema evolution scripts targeting PostgreSQL [CLAUDE.md7-10](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L7-L10)

[Flowchart Diagram]

*Figure 2: Data flow pipeline bridging raw message input through parsing, rule evaluation, behavioral profiling, and persistent storage.*

Sources: `CLAUDE.md:39-116`, `backend/app/services/ingestion/eml_parser.py`, `backend/app/services/analysis/rule_engine.py`

---

## Child Page References

The following child pages provide granular technical documentation for setting up, operating, and extending Express-Guard:

- **Getting Started & Configuration**: For details on local development setup, environment variables, Docker Compose orchestration for PostgreSQL 17, Alembic migration workflows, and Python/Node.js runtime requirements, see [Getting Started & Configuration](/internkid/ExpressGuard/1.1-getting-started-and-configuration).
- **Batch Tooling, Sample Fixtures & Project Artifacts**: For details on root-level operational scripts (`convert_and_ingest_enron.py` corpus conversion), sample EML test fixtures (`bec_test_v2.eml`), and repository documentation artifacts, see [Batch Tooling, Sample Fixtures & Project Artifacts](/internkid/ExpressGuard/1.2-batch-tooling-sample-fixtures-and-project-artifacts).

Sources: `CLAUDE.md:32-37, 58-73`

---

# 1.1-Getting-Started-&-Configuration

# Getting Started & Configuration
Relevant source files
- [CLAUDE.md](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1)
- [alembic.ini](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/alembic.ini)
- [backend/alembic.ini](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic.ini)
- [backend/requirements.txt](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt)
- [docker-compose.yml](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml)
- [frontend/package.json](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/frontend/package.json)

## Purpose & Scope

This page documents the local development setup, environment variables, Docker Compose container orchestration, PostgreSQL database initialization, Alembic migration workflow, and runtime requirements for the Express-Guard email-security platform. It covers everything required to spin up the backing database, configure environment variables, execute database schema migrations, and run the FastAPI backend and React frontend services locally.

Sources: [CLAUDE.md1-37](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L1-L37)[docker-compose.yml1-16](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L1-L16)

---

## Runtime & System Requirements

Express-Guard requires specific runtime environments for both its backend (Python 3.12) and frontend (Node.js with React 19/Vite) services, alongside a persistent PostgreSQL database instance [CLAUDE.md7-14](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L7-L14)

### Backend Dependencies

The backend relies on Python 3.12 and a set of core packages defined in `backend/requirements.txt`[backend/requirements.txt1-34](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L1-L34) Key libraries include:

- **Web Framework:**`fastapi==0.116.1`[backend/requirements.txt6](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L6-L6) and `uvicorn==0.35.0`[backend/requirements.txt26](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L26-L26)
- **ORM & Database Drivers:**`SQLAlchemy==2.0.43`[backend/requirements.txt21](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L21-L21)`alembic==1.16.4`[backend/requirements.txt1](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L1-L1) and `psycopg==3.2.9`[backend/requirements.txt13](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L13-L13)
- **Security & Rate Limiting:**`PyJWT==2.10.1`[backend/requirements.txt29](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L29-L29) and `slowapi==0.1.10`[backend/requirements.txt30](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L30-L30)
- **Machine Learning & NLP:**`sentence-transformers==6.1.0`[backend/requirements.txt32](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L32-L32) and `torch==2.14.0`[backend/requirements.txt33](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L33-L33)
- **Reporting:**`reportlab==5.0.1`[backend/requirements.txt34](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L34-L34)

### Frontend Dependencies

The frontend is built with React 19, Vite, and Tailwind CSS, managed via `frontend/package.json`[frontend/package.json1-32](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/frontend/package.json#L1-L32) It requires Node.js and npm/yarn for local bundling and development server execution.

Sources: [CLAUDE.md7-14](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L7-L14)[backend/requirements.txt1-34](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/requirements.txt#L1-L34)[frontend/package.json1-32](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/frontend/package.json#L1-L32)

---

## Docker Compose Orchestration

Database persistence is handled via Docker Compose, running a dedicated PostgreSQL 17 container [CLAUDE.md36](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L36-L36)

The container configuration is specified in `docker-compose.yml`[docker-compose.yml1-16](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L1-L16):

- **Container Name:**`express-guard-db`[docker-compose.yml4](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L4-L4)
- **Image:**`postgres:17`[docker-compose.yml3](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L3-L3)
- **Database Name:**`express_guard`[docker-compose.yml7](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L7-L7)
- **Credentials:** Username `express_guard`, Password `express_guard_dev`[docker-compose.yml8-9](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L8-L9)
- **Port Mapping:**`5432:5432`[docker-compose.yml10-11](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L10-L11)
- **Volume:** Persistent Docker volume `postgres_data` mounted to `/var/lib/postgresql/data`[docker-compose.yml12-16](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L12-L16)

To start the database instance in the background, run:

```
docker compose up -d postgres
```

```

```

Sources: [CLAUDE.md126-130](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L126-L130)[docker-compose.yml1-16](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/docker-compose.yml#L1-L16)

---

## Environment Variables & Configuration

The backend application requires configuration settings, typically supplied via environment variables or a local `.env` file.

| Variable Name | Default / Example | Description |
| --- | --- | --- |
| `DATABASE_URL` | `postgresql+psycopg://express_guard:express_guard_dev@localhost:5432/express_guard` | SQLAlchemy connection string for PostgreSQL. |
| `JWT_SECRET_KEY` | *Secret string* | Cryptographic key used to sign and verify JSON Web Tokens (JWT). |
| `CORS_ORIGINS` | `http://localhost:5173` | Allowed origins for Cross-Origin Resource Sharing. |

Sources: [CLAUDE.md131-133](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L131-L133)[alembic.ini87](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/alembic.ini#L87-L87)[backend/alembic.ini5](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic.ini#L5-L5)

---

## Database Initialization & Alembic Migration Workflow

Database schema evolution is managed through Alembic [CLAUDE.md10](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L10-L10) The repository maintains migration configuration via `alembic.ini`[alembic.ini1-146](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/alembic.ini#L1-L146) and `backend/alembic.ini`[backend/alembic.ini1-37](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic.ini#L1-L37) pointing to the `backend/alembic` script location [alembic.ini8](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/alembic.ini#L8-L8)

To apply all pending database migrations up to the latest revision (`head`), execute:

```
alembic -c backend\alembic.ini upgrade head
```

```

```

Sources: [CLAUDE.md133-136](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L133-L136)[alembic.ini1-88](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/alembic.ini#L1-L88)[backend/alembic.ini1-37](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic.ini#L1-L37)

---

## Local Development Execution & Verification

Once the database is running and migrations are applied, start the backend FastAPI service and the frontend development server.

### 1. Start the FastAPI Backend

Activate the local Python virtual environment and launch `uvicorn`[CLAUDE.md120-142](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L120-L142):

```
.venv\Scripts\Activate.ps1
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Verify backend health:

```
curl.exe http://127.0.0.1:8000/health
```

### 2. Start the React Frontend

Navigate to the `frontend/` directory, install dependencies, and run the Vite development server:

```
cd frontend
npm install
npm run dev
```

Sources: [CLAUDE.md118-149](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L118-L149)[frontend/package.json1-32](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/frontend/package.json#L1-L32)

---

# 1.2-Batch-Tooling,-Sample-Fixtures-&-Project-Artifacts

# Batch Tooling, Sample Fixtures & Project Artifacts
Relevant source files
- [.gitignore](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore)
- [Express_Guard_Academic_Seminar_Report.docx](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/Express_Guard_Academic_Seminar_Report.docx)
- [bec_test_v2.eml](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/bec_test_v2.eml)
- [convert_and_ingest_enron.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/convert_and_ingest_enron.py)

## Purpose & Scope

This page provides a comprehensive architectural and operational breakdown of the root-level utilities, test fixtures, and documentation artifacts supplied with Express-Guard. Specifically, it covers the bulk Enron corpus conversion and ingestion utility (`convert_and_ingest_enron.py`), malicious EML test fixtures (`bec_test_v2.eml`) designed for Business Email Compromise (BEC) scenario validation, and core repository artifacts such as the academic seminar report and `.gitignore` safety boundaries.

---

## 1. Root-Level Operational Scripts & Bulk Ingestion

Express-Guard provides standalone python scripts at the repository root to support bulk data provisioning, performance testing, and corpus conversion. The primary script for this purpose is `convert_and_ingest_enron.py`, which parses raw comma-separated Enron email data and feeds it directly into the transactional PostgreSQL backend via the ingestion pipeline.

### Architectural Data Flow

The script operates in two main phases:

1. **Corpus Conversion Phase**: Reads raw message records from a source CSV file, validates column integrity, and serializes individual records into RFC 822 compliant `.eml` files within a managed output directory.
2. **Transactional Ingestion Phase**: Opens a database session, iterates through the generated files, and invokes the backend `ingest_eml` service to process headers, extract entities, evaluate rules, and persist forensic structures.

```

```

Sources: [convert_and_ingest_enron.py1-127](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/convert_and_ingest_enron.py#L1-L127)[.gitignore34-37](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore#L34-L37)

### Key Functions & Implementation Details

- **`configure_csv_field_limit()`**: Dynamically configures Python's `csv` module field size limit to prevent `_csv.Error` exceptions when handling excessively large raw email payloads from historical datasets [convert_and_ingest_enron.py19-27](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/convert_and_ingest_enron.py#L19-L27)
- **`convert_messages(source, output_dir, limit)`**: Validates the presence of the `message` column in `csv.DictReader`, enforces positive limit constraints, and writes individual sequential files (`enron_00001.eml`, etc.) using UTF-8 encoding with replacement error handling [convert_and_ingest_enron.py29-59](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/convert_and_ingest_enron.py#L29-L59)
- **`ingest_messages(eml_files, user_id)`**: Manages bulk database interaction using SQLAlchemy session local wrappers (`SessionLocal()`). It traps exceptions on a per-file basis, triggers transactional rollbacks (`db.rollback()`) on failure, and logs execution progress [convert_and_ingest_enron.py62-93](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/convert_and_ingest_enron.py#L62-L93)

Sources: [convert_and_ingest_enron.py1-127](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/convert_and_ingest_enron.py#L1-L127)

---

## 2. Sample EML Test Fixtures (`bec_test_v2.eml`)

To validate detection mechanisms for advanced phishing and Business Email Compromise (BEC) attacks without relying on live external threats, Express-Guard includes curated raw RFC 822 test fixtures.

### BEC Scenario Breakdown

`bec_test_v2.eml` simulates an executive spoofing attack paired with a disguised malicious payload:

- **Header Forgery & Authentication Failure**: Implements deceptive sender addressing (`ceo-office@company-exec-update.com`) and explicit authentication result headers demonstrating `spf=fail`, `dkim=fail`, and `dmarc=fail`[bec_test_v2.eml1-9](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/bec_test_v2.eml#L1-L9)
- **Psychological Urgency & Social Engineering**: Features body text demanding an immediate wire transfer under strict Non-Disclosure Agreement (NDA) constraints to bypass standard verification channels [bec_test_v2.eml17-26](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/bec_test_v2.eml#L17-L26)
- **Double Extension Payload**: Includes a multi-part attachment named `wire_instructions.pdf.bat` containing executable batch instructions masked as a PDF document [bec_test_v2.eml29-34](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/bec_test_v2.eml#L29-L34)

```

```

Sources: [bec_test_v2.eml1-34](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/bec_test_v2.eml#L1-L34)

---

## 3. Project Documentation & Repository Artifacts

In addition to operational scripts and test emails, the repository contains formal project artifacts and exclusion filters that govern developer workflow and build cleanliness.

### Academic Seminar Report

The root directory houses `Express_Guard_Academic_Seminar_Report.docx`, an OpenXML Word document detailing the theoretical foundations, architectural design, and experimental evaluation of the Express-Guard platform. This serves as the primary academic reference document for the system's design choices, threat models, and detection metrics.

### Version Control & Exclusion Boundaries (`.gitignore`)

The `.gitignore` file explicitly defines exclusion rules to prevent sensitive credentials, local database instances, bulk corpora, and trained ML artifacts from leaking into version control:

- **Environment & Secrets**: Excludes root and backend `.env` files, local alembic configurations, private keys, and password hashes [.gitignore1-7](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore#L1-L7)
- **Runtime Caches**: Ignores Python virtual environments (`.venv/`), bytecode caches, and pytest/mypy/ruff caches [.gitignore9-15](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore#L9-L15)
- **Generated Corpus**: Suppresses local Enron conversion directories (`enron_eml_files/`) and bulk CSV datasets (`emails.csv`) [.gitignore34-37](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore#L34-L37)
- **Model Weights**: Excludes fine-tuned local model weights (`backend/app/models/custom_minilm_v1/`) which are regenerated via training pipelines [.gitignore38-39](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore#L38-L39)

Sources: [Express_Guard_Academic_Seminar_Report.docx1-177](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/Express_Guard_Academic_Seminar_Report.docx#L1-L177)[.gitignore1-39](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/.gitignore#L1-L39)

---

# 2-Backend-Architecture

# Backend Architecture
Relevant source files
- [CLAUDE.md](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1)
- [backend/app/main.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/main.py)

## Purpose and Scope

This page provides an architectural overview of the Express-Guard backend, built on Python 3.12, FastAPI, SQLAlchemy 2, and PostgreSQL [CLAUDE.md7-10](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L7-L10) It summarizes the system layout, routing structure, middleware pipeline, and data persistence layers, linking to dedicated child pages for deep technical details.

Sources: `CLAUDE.md:7-10`, `backend/app/main.py:46-50`

---

## 1. High-Level Backend Topology

The backend application is initialized within `backend/app/main.py`, assembling API routers, security middleware, rate limiters, and database seeding routines into a unified FastAPI instance [backend/app/main.py46-110](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/main.py#L46-L110)

Title: FastAPI Request Processing and Middleware Pipeline

[Flowchart Diagram]

Sources: `backend/app/main.py:46-106`

---

## 2. Child Page Overviews

### Application Entrypoint & Core Infrastructure

The core infrastructure governs application startup, configuration management, logging redaction, rate limiting, and database session lifecycles [backend/app/main.py16-54](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/main.py#L16-L54) The `SensitiveDataFilter` sanitizes sensitive payloads such as bearer tokens and raw email bodies from application logs [backend/app/main.py25-39](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/main.py#L25-L39)

For deep technical details, see [Application Entrypoint & Core Infrastructure](/internkid/ExpressGuard/2.1-application-entrypoint-and-core-infrastructure).

Sources: `backend/app/main.py:16-54`, `CLAUDE.md:20-25`

---

### Authentication, Security & User Management

Security is enforced using JWT bearer tokens, password hashing, and SlowAPI rate limiting on sensitive routes like authentication endpoints [CLAUDE.md11-113](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L11-L113) Subresource endpoints verify user ownership via helper utilities such as `_get_owned_analysis` to prevent unauthorized cross-tenant access [CLAUDE.md115](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L115-L115)

For deep technical details, see [Authentication, Security & User Management](/internkid/ExpressGuard/2.2-authentication-security-and-user-management).

Sources: `CLAUDE.md:11`, `CLAUDE.md:112-115`, `backend/app/main.py:11-12`

---

### Data Models & Database Migrations

The relational database layer is defined using SQLAlchemy 2 ORM models, mapping forensic artifacts including analyses, email metadata, findings, URLs, attachments, received hops, timeline events, audit events, sender profiles, rules, and users [CLAUDE.md23-53](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L23-L53) Schema evolution is managed via Alembic [CLAUDE.md29](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L29-L29)

For deep technical details, see [Data Models & Database Migrations](/internkid/ExpressGuard/2.3-data-models-and-database-migrations).

Sources: `CLAUDE.md:23`, `CLAUDE.md:29`, `CLAUDE.md:46-53`

---

## 3. Module Dependency Architecture

Title: Backend Module and Service Dependency Map

[Flowchart Diagram]

Sources: `CLAUDE.md:20-28`, `backend/app/main.py:11-19`

---

# 2.1-Application-Entrypoint-&-Core-Infrastructure

# Application Entrypoint & Core Infrastructure
Relevant source files
- [backend/app/core/base.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/core/base.py)
- [backend/app/core/config.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/core/config.py)
- [backend/app/core/database.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/core/database.py)
- [backend/app/core/limiter.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/core/limiter.py)
- [backend/app/main.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/main.py)
- [backend/app/services/database_service.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/database_service.py)

## Purpose and Scope

This document covers the technical architecture and implementation details of the Express-Guard backend entrypoint (`backend/app/main.py`) and its supporting core infrastructure modules (`backend/app/core/`). This layer initializes the FastAPI application, loads environment-based configuration, manages database connections and transactional session lifecycles, enforces global security policies (CORS, SlowAPI rate limiting), provides regex-based log redaction via `SensitiveDataFilter`, registers global exception handlers, and seeds initial threat-detection rules on startup.

Sources:

- `backend/app/main.py:1-124`
- `backend/app/core/config.py:1-20`
- `backend/app/core/database.py:1-26`

---

## 1. Configuration Management & Environment Settings

Configuration settings are managed via Pydantic's `BaseSettings` within `backend/app/core/config.py`. The `Settings` class reads environment variables from a local `.env` file and exposes core deployment parameters including database connection strings, JWT signing keys, and CORS whitelist origins.

```
class Settings(BaseSettings):
    database_url: str
    jwt_secret_key: str
    cors_origins: str = "http://localhost:5173"
...
```

The `Settings` class provides a helper property `cors_origins_list` that parses comma-separated CORS origins into a typed Python list for middleware consumption.

[Flowchart Diagram]

*(Diagram 1: Configuration flow mapping environment variables to application components)*

Sources:

- `backend/app/core/config.py:1-18`

---

## 2. Database Engine & Session Lifecycle

Database connectivity is implemented using SQLAlchemy 2.0. The declarative base class is defined in `backend/app/core/base.py`, establishing the foundation for all ORM models.

The database engine and session factory are instantiated in `backend/app/core/database.py`:

- `engine`: Created via `create_engine()` with `pool_pre_ping=True` enabled to prevent stale connections.
- `SessionLocal`: Configured as a session maker with `autocommit=False` and `autoflush=False`.
- `get_db()`: A FastAPI dependency generator yielding transactional sessions and ensuring cleanup via `try...finally` blocks (`db.close()`).
- `check_database()`: A liveness validation helper executing a lightweight `SELECT 1` query against the active session.

```

```

*(Diagram 2: Database session dependency lifecycle)*

Sources:

- `backend/app/core/base.py:1-5`
- `backend/app/core/database.py:1-26`
- `backend/app/services/database_service.py:1-10`

---

## 3. Application Bootstrap, Middleware & Security Filters

The core application instance is initialized in `backend/app/main.py`.

### SensitiveDataFilter Log Redaction

To prevent sensitive credentials, authorization headers, and raw email bodies from appearing in stdout or file logs, `SensitiveDataFilter` inherits from `logging.Filter` and applies compiled regular expressions to sanitize log records. It automatically strips Bearer tokens, passwords, secrets, and email body payloads across the root logger, `express_guard`, and Uvicorn access/error loggers.

```
class SensitiveDataFilter(logging.Filter):
    _patterns = (
        (re.compile(r"(?i)(authorization\s*:\s*bearer\s+)[^\s,]+"), r"\1[REDACTED]"),
        (re.compile(r"(?i)(\b(?:token|password|passwd|secret|credential)\b\s*[=:]\s*)[^\s,;]+"), r"\1[REDACTED]"),
        (re.compile(r"(?is)(\b(?:body_text|eml_body|email_body)\b\s*[=:]\s*).*$"), r"\1[REDACTED]"),
    )
```

### Rate Limiting and CORS Middleware

- **SlowAPI Rate Limiter**: Initialized via `limiter` in `backend/app/core/limiter.py` using remote IP addresses as keys (`get_remote_address`). Attached to `app.state.limiter` with a registered exception handler for `RateLimitExceeded`.
- **CORS Middleware**: Configured with allowed origins derived from `settings.cors_origins_list`, supporting credentials, methods, and headers.

Sources:

- `backend/app/core/limiter.py:1-5`
- `backend/app/main.py:22-62`

---

## 4. Global Exception Handlers & API Routers

Uncaught exceptions and validation errors are intercepted by custom exception handlers to guarantee structured JSON error responses.

- **Validation Exception Handler (`RequestValidationError`)**: Catches Pydantic validation failures and maps them to a uniform 422 Unprocessable Entity payload containing error location (`loc`), message (`msg`), and error type (`type`).
- **Global Exception Handler (`Exception`)**: Catches unhandled server errors, logs the full stack trace via `logger.exception()`, and returns a generic 500 Internal Server Error response.

[Flowchart Diagram]

*(Diagram 3: Exception handling and request routing flow)*

### Router Registration & Startup Seeding

After configuring middleware and exception handlers, `main.py` mounts the primary API routers:

1. `user_router`
2. `auth_router`
3. `ingestion_router`
4. `analyses_router`
5. `rules_router`

Upon startup, a database session is instantiated using `SessionLocal()` to execute `seed_rules(_seed_session)`, populating the rule catalog. Finally, liveness and health check endpoints are exposed at `/` and `/health`.

Sources:

- `backend/app/main.py:11-124`
- `backend/app/services/rules/seed_rules.py`

---

# 2.2-Authentication,-Security-&-User-Management

# Authentication, Security & User Management
Relevant source files
- [backend/app/api/auth.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py)
- [backend/app/api/users.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py)
- [backend/app/core/security.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/core/security.py)
- [backend/app/models/user.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/user.py)
- [backend/app/schemas/auth.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/schemas/auth.py)
- [backend/app/schemas/user.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/schemas/user.py)
- [backend/app/services/auth_service.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/auth_service.py)

Express-Guard's authentication, security, and user management subsystem provides cryptographic password hashing, stateless JSON Web Token (JWT) bearer authentication, rate-limiting protection against brute-force attacks via SlowAPI, strict input validation, and user ownership scoping across API boundaries.

---

## 1. Password Hashing & Cryptographic Security

Express-Guard uses the Argon2 password-hashing algorithm via the `argon2-cffi` library (`backend/app/services/auth_service.py`) for credential security. Argon2 is memory-hard and resistant to GPU-based cracking attacks.

Password management functions are encapsulated in `backend/app/services/auth_service.py`:

- `hash_password(password: str) -> str`: Generates a secure Argon2 hash string from plain-text passwords [backend/app/services/auth_service.py8-9](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/auth_service.py#L8-L9)
- `verify_password(password: str, password_hash: str) -> bool`: Safely validates a plain-text password against an stored hash, catching verification and format mismatches [backend/app/services/auth_service.py12-21](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/auth_service.py#L12-L21)

Input validation and sanitization for user creation are enforced via Pydantic validators in `backend/app/schemas/user.py`:

- Email addresses are normalized to lowercase, stripped of whitespace, checked against a standard email regex pattern, and limited to 254 characters [backend/app/schemas/user.py14-22](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/schemas/user.py#L14-L22)
- Passwords must be between 8 and 128 characters in length [backend/app/schemas/user.py24-33](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/schemas/user.py#L24-L33)

Sources:

- `backend/app/services/auth_service.py`[backend/app/services/auth_service.py1-21](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/auth_service.py#L1-L21)
- `backend/app/schemas/user.py`[backend/app/schemas/user.py1-41](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/schemas/user.py#L1-L41)

---

## 2. JWT Token Lifecycle & Bearer Authentication

Authentication state is stateless, relying on JSON Web Tokens (JWT) signed with HMAC-SHA256 (`HS256`). Token parameters and helper functions are defined in `backend/app/core/security.py`.

[Flowchart Diagram]

*Figure 2.2.1: JWT issuance and validation lifecycle.*

Sources:

- `backend/app/core/security.py`[backend/app/core/security.py1-57](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/core/security.py#L1-L57)
- `backend/app/api/auth.py`[backend/app/api/auth.py18-52](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py#L18-L52)

---

## 3. Rate Limiting & API Security

To prevent credential stuffing and brute-force attacks, SlowAPI rate-limiting decorators are applied to sensitive entrypoints.

- The login endpoint (`/api/auth/login`) is restricted to `5/minute` using `@limiter.limit("5/minute")`[backend/app/api/auth.py18-19](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py#L18-L19)
- The user registration endpoint (`POST /api/users/`) is similarly restricted to `5/minute`[backend/app/api/users.py15-16](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L15-L16)

When a client exceeds this threshold, SlowAPI raises a `429 Too Many Requests` HTTP exception.

Sources:

- `backend/app/api/auth.py`[backend/app/api/auth.py18-24](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py#L18-L24)
- `backend/app/api/users.py`[backend/app/api/users.py15-21](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L15-L21)

---

## 4. User Management & Ownership Scoping

User accounts are stored in PostgreSQL using the `User` SQLAlchemy ORM model (`backend/app/models/user.py`).

[Flowchart Diagram]

*Figure 2.2.2: User creation and resource ownership validation flow.*

### Ownership Scoping Rules

- When fetching user profiles via `GET /api/users/{user_id}`, the system validates that the requested `user_id` matches the `current_user_id` extracted from the bearer token [backend/app/api/users.py55-65](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L55-L65) If a user attempts to query another user's ID, the API returns a `404 Not Found` response to prevent IDOR (Insecure Direct Object Reference) enumeration [backend/app/api/users.py61-65](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L61-L65)

Sources:

- `backend/app/models/user.py`[backend/app/models/user.py1-17](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/user.py#L1-L17)
- `backend/app/api/users.py`[backend/app/api/users.py1-74](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L1-L74)

---

## 5. Endpoints Reference

### `/api/auth` Endpoints

- **`POST /api/auth/login`**: Accepts `LoginRequest` (email and password), validates credentials against the database, and returns a `LoginResponse` containing an `access_token`, `token_type` ("bearer"), and basic user metadata [backend/app/api/auth.py18-52](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py#L18-L52)[backend/app/schemas/auth.py4-11](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/schemas/auth.py#L4-L11) Rate-limited to 5 requests per minute [backend/app/api/auth.py19](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py#L19-L19)
- **`GET /api/auth/me`**: Requires a valid JWT bearer token via `get_current_user_id`, retrieves the current user record from the database, and returns user identity attributes (`id`, `email`) [backend/app/api/auth.py55-71](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py#L55-L71)

### `/api/users` Endpoints

- **`POST /api/users/`**: Accepts `UserCreate` payloads, checks for existing email collisions, hashes the password via `hash_password`, persists the new `User` entity, and returns a `UserResponse` object [backend/app/api/users.py15-52](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L15-L52) Rate-limited to 5 requests per minute [backend/app/api/users.py16](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L16-L16)
- **`GET /api/users/{user_id}`**: Retrieves user details by ID, enforcing strict ownership verification (`user_id == current_user_id`) [backend/app/api/users.py55-74](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L55-L74)

Sources:

- `backend/app/api/auth.py`[backend/app/api/auth.py1-71](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/auth.py#L1-L71)
- `backend/app/api/users.py`[backend/app/api/users.py1-74](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/api/users.py#L1-L74)
- `backend/app/schemas/auth.py`[backend/app/schemas/auth.py1-11](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/schemas/auth.py#L1-L11)

---

# 2.3-Data-Models-&-Database-Migrations

# Data Models & Database Migrations
Relevant source files
- [backend/alembic/env.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic/env.py)
- [backend/alembic/versions/26fddc8bb2d8_add_sender_profiles_and_email_body_.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic/versions/26fddc8bb2d8_add_sender_profiles_and_email_body_.py)
- [backend/alembic/versions/7c2f1a9d4e6b_scope_sender_profiles_by_user.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic/versions/7c2f1a9d4e6b_scope_sender_profiles_by_user.py)
- [backend/alembic/versions/89eb793c048e_scope_analysis_sha_uniqueness_by_user.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic/versions/89eb793c048e_scope_analysis_sha_uniqueness_by_user.py)
- [backend/app/models/analysis.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/analysis.py)
- [backend/app/models/attachment.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/attachment.py)
- [backend/app/models/audit_event.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/audit_event.py)
- [backend/app/models/email_metadata.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/email_metadata.py)
- [backend/app/models/finding.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/finding.py)
- [backend/app/models/received_hop.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/received_hop.py)
- [backend/app/models/rule.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/rule.py)
- [backend/app/models/sender_profile.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/sender_profile.py)
- [backend/app/models/timeline_event.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/timeline_event.py)
- [backend/app/models/url.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/url.py)

## Purpose and Scope

This page provides full technical documentation for the SQLAlchemy 2 Object-Relational Mapping (ORM) data models and the Alembic database migration environment within Express-Guard. It details the schema definitions for forensic analysis artifacts, email metadata, rule evaluation findings, user-scoped sender profiles, and the evolutionary migration path managed via Alembic.

---

## 1. SQLAlchemy 2 Declarative Base & Session Configuration

Express-Guard adopts SQLAlchemy 2 style typing with `Mapped` and `mapped_column` constructs across all entity definitions. The database metadata is centralized to enable schema introspection and automated migration generation through Alembic.

The migration runtime environment (`backend/alembic/env.py`) configures both offline script generation and online transactional connection execution against PostgreSQL. It imports the declarative base metadata (`target_metadata = Base.metadata`) to track schema drift.

[Flowchart Diagram]

*Figure 1: SQLAlchemy Metadata Integration with Alembic Environment*

Sources: `backend/alembic/env.py:1-53`

---

## 2. Core Forensic & Operational Data Models

Express-Guard's persistent storage is designed around multi-tenant user scoping, strict relational cascades (`ondelete="CASCADE"`), and forensic tracking.

[Flowchart Diagram]

*Figure 2: Express-Guard Entity-Relationship Mapping to Code Artifacts*

Sources: `backend/app/models/analysis.py:9-55`, `backend/app/models/email_metadata.py:9-25`, `backend/app/models/finding.py:7-30`, `backend/app/models/sender_profile.py:9-48`

### 2.1 Analysis Model

The `Analysis` entity represents a single processed EML ingestion event. It maintains foreign key scoping to the owning user and ensures that SHA-256 digests are unique per user rather than globally.

- **Primary Key**: `id` (`Integer`, primary key)
- **User Scoping**: `user_id` (`Integer`, foreign key referencing `users.id` with `ondelete="CASCADE"`, indexed) [backend/app/models/analysis.py22-26](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/analysis.py#L22-L26)
- **Deduping**: `sha256` (`String(64)`, indexed, unique constraint combined with `user_id` via `uq_analyses_user_sha256`) [backend/app/models/analysis.py12-32](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/analysis.py#L12-L32)
- **Scoring**: `score` (`Integer`, default `0`), `risk_band` (`String(20)`, default `"Low"`) [backend/app/models/analysis.py34-44](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/analysis.py#L34-L44)
- **Versioning**: `rule_version` (`String(50)`) [backend/app/models/analysis.py46-49](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/analysis.py#L46-L49)
- **Timestamp**: `created_at` (`DateTime`, default `datetime.utcnow`) [backend/app/models/analysis.py51-55](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/analysis.py#L51-L55)

Sources: `backend/app/models/analysis.py:9-55`

### 2.2 EmailMetadata Model

Stores extracted header fields and raw message bodies associated with an `Analysis`.

- **Foreign Key**: `analysis_id` (`Integer`, foreign key referencing `analyses.id`, unique, cascade delete) [backend/app/models/email_metadata.py14-18](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/email_metadata.py#L14-L18)
- **Header Fields**: `from_addr`, `reply_to`, `return_path` (`String(320)`), `subject` (`String(1000)`), `date` (`DateTime`) [backend/app/models/email_metadata.py20-24](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/email_metadata.py#L20-L24)
- **Body Content**: `body_text` (`Text`, nullable) [backend/app/models/email_metadata.py25](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/email_metadata.py#L25-L25)

Sources: `backend/app/models/email_metadata.py:9-25`

### 2.3 Finding Model

Represents individual rule violations or security heuristics triggered during analysis execution.

- **Foreign Key**: `analysis_id` (`Integer`, foreign key referencing `analyses.id`, cascade delete) [backend/app/models/finding.py12-15](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/finding.py#L12-L15)
- **Classification**: `code` (`String(100)`), `category` (`String(100)`), `severity` (`Integer`), `confidence` (`Float`) [backend/app/models/finding.py17-23](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/finding.py#L17-L23)
- **Scoring Attributes**: `rule_weight` (`Float`), `contribution` (`Float`) [backend/app/models/finding.py25-27](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/finding.py#L25-L27)
- **Evidence**: `evidence_text` (`Text`) [backend/app/models/finding.py29](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/finding.py#L29-L29)

Sources: `backend/app/models/finding.py:7-30`

### 2.4 Attachment Model

Tracks files attached to ingested email messages, identifying risky attributes like double extensions or active executable content.

- **Foreign Key**: `analysis_id` (`Integer`, foreign key referencing `analyses.id`, cascade delete) [backend/app/models/attachment.py12-15](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/attachment.py#L12-L15)
- **File Metadata**: `filename` (`String(500)`), `mime_type` (`String(255)`), `sha256` (`String(64)`), `size_bytes` (`Integer`) [backend/app/models/attachment.py17-23](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/attachment.py#L17-L23)
- **Flags**: `is_active_content` (`Boolean`), `double_ext` (`Boolean`) [backend/app/models/attachment.py25-27](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/attachment.py#L25-L27)

Sources: `backend/app/models/attachment.py:7-28`

### 2.5 ReceivedHop Model

Captures SMTP routing hops parsed from `Received` headers to analyze delivery paths and transit delays.

- **Foreign Key**: `analysis_id` (`Integer`, foreign key referencing `analyses.id`, cascade delete) [backend/app/models/received_hop.py14-17](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/received_hop.py#L14-L17)
- **Routing Details**: `hop_index` (`Integer`), `delay_seconds` (`Float`), `parsed_from` (`String(500)`), `parsed_by` (`String(500)`), `timestamp` (`DateTime`) [backend/app/models/received_hop.py19-27](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/received_hop.py#L19-L27)

Sources: `backend/app/models/received_hop.py:9-27`

### 2.6 SenderProfile Model

Maintains behavioral sender baselines, tracking Exponential Moving Average (EMA) embedding centroids for behavioral anomaly detection.

- **Unique Constraint**: `uq_sender_profiles_user_email` scoped by `user_id` and `sender_email`[backend/app/models/sender_profile.py11-17](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/sender_profile.py#L11-L17)
- **Foreign Key**: `user_id` (`Integer`, foreign key referencing `users.id`, indexed, cascade delete) [backend/app/models/sender_profile.py21-25](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/sender_profile.py#L21-L25)
- **Attributes**: `sender_email` (`String(320)`), `observation_count` (`Integer`), `centroid_vector` (`JSON`), `last_updated` (`DateTime`) [backend/app/models/sender_profile.py27-47](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/sender_profile.py#L27-L47)

Sources: `backend/app/models/sender_profile.py:9-48`

### 2.7 Rule Model

Defines the rule catalog metadata used by the rule engine and scoring pipelines.

- **Unique Code**: `code` (`String(100)`, indexed, unique) [backend/app/models/rule.py14-18](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/rule.py#L14-L18)
- **Metadata**: `name` (`String(255)`), `category` (`String(100)`), `description` (`Text`) [backend/app/models/rule.py20-24](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/rule.py#L20-L24)
- **Configuration**: `weight` (`Float`), `enabled` (`Boolean`), `version` (`String(50)`), `created_at` (`DateTime`) [backend/app/models/rule.py26-35](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/rule.py#L26-L35)

Sources: `backend/app/models/rule.py:9-36`

### 2.8 AuditEvent Model

Records system-wide administrative actions and security events linked optionally to analyses.

- **Foreign Key**: `analysis_id` (`Integer`, foreign key referencing `analyses.id`, `ondelete="SET NULL"`, nullable) [backend/app/models/audit_event.py14-17](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/audit_event.py#L14-L17)
- **Attributes**: `action` (`String(255)`), `actor` (`String(255)`), `details` (`Text`), `created_at` (`DateTime`) [backend/app/models/audit_event.py19-28](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/models/audit_event.py#L19-L28)

Sources: `backend/app/models/audit_event.py:9-28`

---

## 3. Alembic Migration Environment & Schema Evolution History

Database schema changes are managed via version-controlled Alembic migration scripts located in `backend/alembic/versions/`.

[Flowchart Diagram]

*Figure 3: Alembic Schema Evolution History and Script Mapping*

Sources: `backend/alembic/versions/89eb793c048e_scope_analysis_sha_uniqueness_by_user.py:1-37`, `backend/alembic/versions/26fddc8bb2d8_add_sender_profiles_and_email_body_.py:1-57`, `backend/alembic/versions/7c2f1a9d4e6b_scope_sender_profiles_by_user.py:1-153`

### 3.1 Migration Evolution Details

1. **`89eb793c048e_scope_analysis_sha_uniqueness_by_user.py`**

- Alters the unique constraint on `analyses` table from a global `sha256` index to a composite unique constraint `uq_analyses_user_sha256` (`user_id`, `sha256`), allowing different users to ingest identical EML files independently [backend/alembic/versions/89eb793c048e_scope_analysis_sha_uniqueness_by_user.py21-27](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic/versions/89eb793c048e_scope_analysis_sha_uniqueness_by_user.py#L21-L27)
2. **`26fddc8bb2d8_add_sender_profiles_and_email_body_.py`**

- Adds the `body_text``Text` column to the `email_metadata` table.
- Creates the `sender_profiles` table with columns `id`, `sender_email`, `observation_count`, `centroid_vector` (JSON), and `last_updated`, establishing a unique index on `sender_email`[backend/alembic/versions/26fddc8bb2d8_add_sender_profiles_and_email_body_.py21-45](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic/versions/26fddc8bb2d8_add_sender_profiles_and_email_body_.py#L21-L45)
3. **`7c2f1a9d4e6b_scope_sender_profiles_by_user.py`**

- Transitions `sender_profiles` from global uniqueness to multi-tenant user scoping.
- Extracts sender email expressions, cleans angle brackets, handles data cleanup for cross-user sender email collisions, adds a non-null `user_id` foreign key with cascade deletion, and enforces a composite unique constraint `uq_sender_profiles_user_email` (`user_id`, `sender_email`) [backend/alembic/versions/7c2f1a9d4e6b_scope_sender_profiles_by_user.py20-128](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/alembic/versions/7c2f1a9d4e6b_scope_sender_profiles_by_user.py#L20-L128)

Sources: `backend/alembic/versions/89eb793c048e_scope_analysis_sha_uniqueness_by_user.py:1-37`, `backend/alembic/versions/26fddc8bb2d8_add_sender_profiles_and_email_body_.py:1-57`, `backend/alembic/versions/7c2f1a9d4e6b_scope_sender_profiles_by_user.py:1-153`

---

# 3-Email-Ingestion-&-Analysis-Pipeline

# Email Ingestion & Analysis Pipeline
Relevant source files
- [CLAUDE.md](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1)
- [backend/app/services/ingestion/ingestion_service.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py)
- [backend/app/services/rules/rule_engine.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/rules/rule_engine.py)

## Purpose & Scope

The Email Ingestion & Analysis Pipeline is the core intelligence engine of Express-Guard. It transforms raw RFC 822 `.eml` files into structured, scored, and auditable forensic records. The pipeline orchestrates parsing, threat rule execution, URL intelligence enrichment, behavioral machine learning anomaly detection, risk scoring, timeline generation, and transactional persistence to PostgreSQL.

This page provides a high-level architectural overview of the pipeline stages. For deep technical implementation details, consult the respective child pages:

- [EML Parsing & Ingestion Service](/internkid/ExpressGuard/3.1-eml-parsing-and-ingestion-service)
- [Rule Engine, Catalog & Scoring](/internkid/ExpressGuard/3.2-rule-engine-catalog-and-scoring)
- [Behavioral Sender Analysis & ML Pipeline](/internkid/ExpressGuard/3.3-behavioral-sender-analysis-and-ml-pipeline)

```
Pipeline Architecture Flow
```

[Flowchart Diagram]

Sources: [CLAUDE.md41-55](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L41-L55)[backend/app/services/ingestion/ingestion_service.py32-197](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L32-L197)

---

## 3.1 EML Parsing & Ingestion Service

The ingestion service serves as the entrypoint for all email artifacts uploaded via `POST /api/ingestion/eml`. It handles RFC 822 decoding, header and MIME part extraction, received hop chronology, and deduplication. To prevent duplicate storage, each email is hashed using SHA-256 (`sha256`) scoped per user (`Analysis.user_id`), returning existing records immediately if found.

Once parsed, the raw components populate relational database models inside a transactional boundary managed by SQLAlchemy. This includes metadata, received hops, URLs, attachments, timeline events, and audit logs for any rule or parsing anomalies.

For a deep dive into header extraction, MIME parsing, per-user SHA-256 deduplication, and transactional persistence, see [EML Parsing & Ingestion Service](/internkid/ExpressGuard/3.1-eml-parsing-and-ingestion-service).

Sources: [backend/app/services/ingestion/ingestion_service.py32-197](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L32-L197)[backend/app/services/ingestion/eml_parser.py1](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L1-L1)

---

## 3.2 Rule Engine, Catalog & Scoring

The rule engine executes static analysis checks against parsed email components. It uses a fault-isolated execution pattern (`_safe_rule` in `backend/app/services/rules/rule_engine.py:118-155`) ensuring that an exception in a single rule does not crash the broader analysis pipeline. Failed rule executions are captured as `RuleFailure` instances and recorded as `AuditEvent` entries (`backend/app/services/ingestion/ingestion_service.py:111-119`).

Rules span multiple security domains, including authentication protocols (SPF/DKIM/DMARC), sender verification, lookalike detection, URL intelligence, attachment active-content heuristics, and BEC body patterns. Individual rule findings return `RuleResult` objects (`backend/app/services/rules/rule_engine.py:31-39`), which are aggregated and scored into discrete risk bands (`calculate_score` and `get_risk_band` in `backend/app/services/ingestion/ingestion_service.py:83-84`).

For details on the rule catalog, ruleset versioning, and specific rule categories, see [Rule Engine, Catalog & Scoring](/internkid/ExpressGuard/3.2-rule-engine-catalog-and-scoring). For granular coverage of header/auth checks and URL/attachment heuristics, see [Header, Sender & Authentication Rules](/internkid/ExpressGuard/3.2.1-header-sender-and-authentication-rules) and [URL, Attachment & Content Analysis Rules](/internkid/ExpressGuard/3.2.2-url-attachment-and-content-analysis-rules).

Sources: [backend/app/services/rules/rule_engine.py31-155](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/rules/rule_engine.py#L31-L155)[backend/app/services/ingestion/ingestion_service.py83-119](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L83-L119)

---

## 3.3 Behavioral Sender Analysis & ML Pipeline

Beyond static rules, Express-Guard incorporates a behavioral machine learning pipeline that models sender habits over time. The embedding service (`embedding_service.py`) utilizes CPU-first Sentence-Transformers (`custom_minilm_v1` with fallback to `all-MiniLM-L6-v2`) to vectorize email body text into normalized numerical representations.

Each user maintains isolated sender profiles (`sender_profile_service.py`) that track Exponential Moving Average (EMA) centroids of observed messages. When a new email arrives, its body embedding is compared against the sender's established centroid using cosine similarity. If the similarity falls below the dynamic threshold (default base threshold `0.75`), a `BEHAVIORAL_DEVIATION` finding is generated and injected into the scoring engine (`backend/app/services/ingestion/ingestion_service.py:60-81`).

For deep technical details on model architecture, CPU thread tuning, EMA centroid tracking, and fine-tuning scripts, see [Behavioral Sender Analysis & ML Pipeline](/internkid/ExpressGuard/3.3-behavioral-sender-analysis-and-ml-pipeline).

Sources: [CLAUDE.md75-100](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/CLAUDE.md?plain=1#L75-L100)[backend/app/services/ingestion/ingestion_service.py57-81](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L57-L81)

---

# 3.1-EML-Parsing-&-Ingestion-Service

# EML Parsing & Ingestion Service
Relevant source files
- [backend/app/services/analysis/timeline_generator.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py)
- [backend/app/services/ingestion/eml_parser.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py)
- [backend/app/services/ingestion/ingestion_service.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py)

## Purpose and Scope

This page provides a deep technical dive into Express-Guard's email ingestion and parsing architecture, specifically focusing on `backend/app/services/ingestion/eml_parser.py`[backend/app/services/ingestion/eml_parser.py1-301](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L1-L301)`backend/app/services/ingestion/ingestion_service.py`[backend/app/services/ingestion/ingestion_service.py1-197](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L1-L197) and `backend/app/services/analysis/timeline_generator.py`[backend/app/services/analysis/timeline_generator.py1-109](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L1-L109) It details RFC 822 MIME parsing, structural metadata extraction, per-user SHA-256 deduplication, rule-engine invocation, behavioral sender profiling integration, transactional persistence, and timeline generation.

---

## 1. RFC 822 Parsing & Extraction Engine (`eml_parser.py`)

The EML parsing engine transforms raw RFC 822 email byte streams into structured Python dictionaries.

### Core Functions & Constants

- **`MAX_EML_SIZE` & `MAX_TEXT_SCAN_SIZE`**: Defined as `10 * 1024 * 1024` (10 MB) and `5 * 1024 * 1024` (5 MB) respectively, protecting the worker processes from excessive memory allocation during parsing [backend/app/services/ingestion/eml_parser.py14-15](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L14-L15)
- **`parse_eml(data: bytes)`**: Validates input size and emptiness, computes the payload's SHA-256 checksum using `calculate_sha256()`, and invokes `BytesParser(policy=policy.default)` to build a message object model [backend/app/services/ingestion/eml_parser.py242-255](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L242-L255)
- **`parse_email_date(value: str | None)`**: Parses RFC 2822 date strings using `email.utils.parsedate_to_datetime()`. It forces deterministic conversion to naive UTC (`astimezone(timezone.utc).replace(tzinfo=None)`) so that identical `.eml` files produce identical stored timestamps regardless of the host machine's local timezone configuration [backend/app/services/ingestion/eml_parser.py32-56](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L32-L56)
- **`extract_urls(text: str)`**: Utilizes regular expressions (`URL_PATTERN`) to locate HTTP/HTTPS URLs, strips trailing punctuation (`.,;:!?)]}`), normalizes domains via `normalize_domain()`, and deduplicates entries [backend/app/services/ingestion/eml_parser.py17-96](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L17-L96)
- **`extract_body_text(message)`**: Recursively walks multipart MIME structures, skips attachments (`content_disposition == "attachment"`), restricts content types to `text/plain` and `text/html`, decodes text payloads up to `MAX_TEXT_SCAN_SIZE`, and concatenates the resulting strings [backend/app/services/ingestion/eml_parser.py152-194](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L152-L194)
- **`extract_attachments(message)`**: Iterates message parts, extracts binary payloads, computes individual attachment SHA-256 checksums, measures size in bytes, flags active content (e.g., JavaScript MIME types), and detects double extensions (`double_ext`) [backend/app/services/ingestion/eml_parser.py197-239](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L197-L239)
- **`parse_received_header(header: str)` & `_compute_hop_delays()`**: Parses mail relay `Received:` headers using regular expressions to extract timestamp, `parsed_from`, and `parsed_by` attributes, subsequently calculating absolute delay seconds between sequential hops [backend/app/services/ingestion/eml_parser.py100-150](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L100-L150)

Sources: `backend/app/services/ingestion/eml_parser.py`

---

## 2. Transactional Ingestion & Deduplication Pipeline (`ingestion_service.py`)

The ingestion pipeline coordinates parsing, URL enrichment, rule evaluation, behavioral analysis, scoring, and database persistence inside an atomic transaction.

### Ingestion Workflow (`ingest_eml`)

1. **Parsing**: Calls `parse_eml(data)` to obtain structural dictionaries [backend/app/services/ingestion/ingestion_service.py37](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L37-L37)
2. **Per-User Deduplication**: Queries the database for an existing `Analysis` record matching the current `user_id` and email `sha256`. If found, it returns the existing analysis immediately without reprocessing, ensuring that identical emails uploaded by *different* users remain isolated [backend/app/services/ingestion/ingestion_service.py39-49](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L39-L49)
3. **URL Intelligence**: Enriches extracted URLs via `enrich_urls(parsed["urls"])`[backend/app/services/ingestion/ingestion_service.py51](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L51-L51)
4. **Rule Engine Execution**: Runs deterministic detection rules via `run_rules(parsed)` to generate `RuleResult` and `RuleFailure` objects [backend/app/services/ingestion/ingestion_service.py53](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L53-L53)
5. **Behavioral Evaluation**: Invokes `evaluate_sender_behavior()` within a protected `try...except` block. Behavioral findings are appended to `rule_results`, while execution errors are captured as audit events rather than failing the ingestion request [backend/app/services/ingestion/ingestion_service.py57-81](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L57-L81)
6. **Scoring & Risk Banding**: Computes aggregate risk scores via `calculate_score(rule_results)` and assigns a risk band via `get_risk_band(score)`[backend/app/services/ingestion/ingestion_service.py83-84](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L83-L84)
7. **Transactional Persistence**: Adds `Analysis`, `Finding`, `AuditEvent`, `EmailMetadata`, `ReceivedHop`, `URL`, `Attachment`, and `TimelineEvent` records to the SQLAlchemy session, committing atomically via `db.commit()`[backend/app/services/ingestion/ingestion_service.py86-194](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L86-L194)

Sources: `backend/app/services/ingestion/ingestion_service.py`

---

## 3. Forensic Timeline Generation (`timeline_generator.py`)

Express-Guard generates chronological forensic timelines for each ingested email to assist security analysts in tracking mail routing and anomaly discovery.

### Timeline Event Construction

- **`generate_timeline_events(parsed_email, rule_results)`**: Builds a list of timeline event dictionaries containing timestamps, titles, descriptions, and categories [backend/app/services/analysis/timeline_generator.py12-24](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L12-L24)
- **Ingestion Anchor**: Adds an initial `"Email ingested"` event using the email's `header_date`[backend/app/services/analysis/timeline_generator.py27-36](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L27-L36)
- **Routing Hops**: Iterates over parsed `received_hops`, adding routing events with delay metrics. If a hop delay equals or exceeds `LONG_DELAY_THRESHOLD_SECONDS` (3600 seconds), an anomaly event (`"Unusual routing delay"`) is injected [backend/app/services/analysis/timeline_generator.py40-73](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L40-L73)
- **Date Drift Detection**: Compares the `header_date` against the first received hop timestamp. If the drift exceeds `DATE_MISMATCH_THRESHOLD_SECONDS` (3600 seconds), a `"Date header inconsistency"` anomaly event is added [backend/app/services/analysis/timeline_generator.py75-97](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L75-L97)
- **Rule Findings**: Appends all fired `rule_results` as events with `timestamp = None`. PostgreSQL sorts `NULL` timestamps last in ascending order, ensuring timed routing events appear first followed by untimed analytical findings [backend/app/services/analysis/timeline_generator.py99-107](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L99-L107)

Sources: `backend/app/services/analysis/timeline_generator.py`

---

## 4. Architecture & Data Flow Diagrams

### Diagram 1: Ingestion Pipeline Data Flow (Natural Language Space to Code Entity Space)

This diagram maps high-level ingestion concepts to their concrete Python implementations in `eml_parser.py` and `ingestion_service.py`.

```

```

Sources: `backend/app/services/ingestion/eml_parser.py`, `backend/app/services/ingestion/ingestion_service.py`

---

### Diagram 2: Timeline Generation & Audit Mapping

This diagram illustrates how raw email metadata and rule outputs are synthesized into timeline events and audit records via `timeline_generator.py` and `ingestion_service.py`.

```

```

Sources: `backend/app/services/analysis/timeline_generator.py`, `backend/app/services/ingestion/ingestion_service.py`

---

# 3.2-EML-Parsing-&-Ingestion-Service

# EML Parsing & Ingestion Service
Relevant source files
- [backend/app/services/analysis/timeline_generator.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py)
- [backend/app/services/ingestion/eml_parser.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py)
- [backend/app/services/ingestion/ingestion_service.py](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py)

## Purpose and Scope

This page provides a deep technical dive into Express-Guard's email ingestion and parsing architecture, specifically focusing on `backend/app/services/ingestion/eml_parser.py`[backend/app/services/ingestion/eml_parser.py1-301](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L1-L301)`backend/app/services/ingestion/ingestion_service.py`[backend/app/services/ingestion/ingestion_service.py1-197](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L1-L197) and `backend/app/services/analysis/timeline_generator.py`[backend/app/services/analysis/timeline_generator.py1-109](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L1-L109) It details RFC 822 MIME parsing, structural metadata extraction, per-user SHA-256 deduplication, rule-engine invocation, behavioral sender profiling integration, transactional persistence, and timeline generation.

---

## 1. RFC 822 Parsing & Extraction Engine (`eml_parser.py`)

The EML parsing engine transforms raw RFC 822 email byte streams into structured Python dictionaries.

### Core Functions & Constants

- **`MAX_EML_SIZE` & `MAX_TEXT_SCAN_SIZE`**: Defined as `10 * 1024 * 1024` (10 MB) and `5 * 1024 * 1024` (5 MB) respectively, protecting the worker processes from excessive memory allocation during parsing [backend/app/services/ingestion/eml_parser.py14-15](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L14-L15)
- **`parse_eml(data: bytes)`**: Validates input size and emptiness, computes the payload's SHA-256 checksum using `calculate_sha256()`, and invokes `BytesParser(policy=policy.default)` to build a message object model [backend/app/services/ingestion/eml_parser.py242-255](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L242-L255)
- **`parse_email_date(value: str | None)`**: Parses RFC 2822 date strings using `email.utils.parsedate_to_datetime()`. It forces deterministic conversion to naive UTC (`astimezone(timezone.utc).replace(tzinfo=None)`) so that identical `.eml` files produce identical stored timestamps regardless of the host machine's local timezone configuration [backend/app/services/ingestion/eml_parser.py32-56](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L32-L56)
- **`extract_urls(text: str)`**: Utilizes regular expressions (`URL_PATTERN`) to locate HTTP/HTTPS URLs, strips trailing punctuation (`.,;:!?)]}`), normalizes domains via `normalize_domain()`, and deduplicates entries [backend/app/services/ingestion/eml_parser.py17-96](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L17-L96)
- **`extract_body_text(message)`**: Recursively walks multipart MIME structures, skips attachments (`content_disposition == "attachment"`), restricts content types to `text/plain` and `text/html`, decodes text payloads up to `MAX_TEXT_SCAN_SIZE`, and concatenates the resulting strings [backend/app/services/ingestion/eml_parser.py152-194](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L152-L194)
- **`extract_attachments(message)`**: Iterates message parts, extracts binary payloads, computes individual attachment SHA-256 checksums, measures size in bytes, flags active content (e.g., JavaScript MIME types), and detects double extensions (`double_ext`) [backend/app/services/ingestion/eml_parser.py197-239](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L197-L239)
- **`parse_received_header(header: str)` & `_compute_hop_delays()`**: Parses mail relay `Received:` headers using regular expressions to extract timestamp, `parsed_from`, and `parsed_by` attributes, subsequently calculating absolute delay seconds between sequential hops [backend/app/services/ingestion/eml_parser.py100-150](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/eml_parser.py#L100-L150)

Sources: `backend/app/services/ingestion/eml_parser.py`

---

## 2. Transactional Ingestion & Deduplication Pipeline (`ingestion_service.py`)

The ingestion pipeline coordinates parsing, URL enrichment, rule evaluation, behavioral analysis, scoring, and database persistence inside an atomic transaction.

### Ingestion Workflow (`ingest_eml`)

1. **Parsing**: Calls `parse_eml(data)` to obtain structural dictionaries [backend/app/services/ingestion/ingestion_service.py37](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L37-L37)
2. **Per-User Deduplication**: Queries the database for an existing `Analysis` record matching the current `user_id` and email `sha256`. If found, it returns the existing analysis immediately without reprocessing, ensuring that identical emails uploaded by *different* users remain isolated [backend/app/services/ingestion/ingestion_service.py39-49](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L39-L49)
3. **URL Intelligence**: Enriches extracted URLs via `enrich_urls(parsed["urls"])`[backend/app/services/ingestion/ingestion_service.py51](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L51-L51)
4. **Rule Engine Execution**: Runs deterministic detection rules via `run_rules(parsed)` to generate `RuleResult` and `RuleFailure` objects [backend/app/services/ingestion/ingestion_service.py53](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L53-L53)
5. **Behavioral Evaluation**: Invokes `evaluate_sender_behavior()` within a protected `try...except` block. Behavioral findings are appended to `rule_results`, while execution errors are captured as audit events rather than failing the ingestion request [backend/app/services/ingestion/ingestion_service.py57-81](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L57-L81)
6. **Scoring & Risk Banding**: Computes aggregate risk scores via `calculate_score(rule_results)` and assigns a risk band via `get_risk_band(score)`[backend/app/services/ingestion/ingestion_service.py83-84](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L83-L84)
7. **Transactional Persistence**: Adds `Analysis`, `Finding`, `AuditEvent`, `EmailMetadata`, `ReceivedHop`, `URL`, `Attachment`, and `TimelineEvent` records to the SQLAlchemy session, committing atomically via `db.commit()`[backend/app/services/ingestion/ingestion_service.py86-194](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/ingestion/ingestion_service.py#L86-L194)

Sources: `backend/app/services/ingestion/ingestion_service.py`

---

## 3. Forensic Timeline Generation (`timeline_generator.py`)

Express-Guard generates chronological forensic timelines for each ingested email to assist security analysts in tracking mail routing and anomaly discovery.

### Timeline Event Construction

- **`generate_timeline_events(parsed_email, rule_results)`**: Builds a list of timeline event dictionaries containing timestamps, titles, descriptions, and categories [backend/app/services/analysis/timeline_generator.py12-24](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L12-L24)
- **Ingestion Anchor**: Adds an initial `"Email ingested"` event using the email's `header_date`[backend/app/services/analysis/timeline_generator.py27-36](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L27-L36)
- **Routing Hops**: Iterates over parsed `received_hops`, adding routing events with delay metrics. If a hop delay equals or exceeds `LONG_DELAY_THRESHOLD_SECONDS` (3600 seconds), an anomaly event (`"Unusual routing delay"`) is injected [backend/app/services/analysis/timeline_generator.py40-73](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L40-L73)
- **Date Drift Detection**: Compares the `header_date` against the first received hop timestamp. If the drift exceeds `DATE_MISMATCH_THRESHOLD_SECONDS` (3600 seconds), a `"Date header inconsistency"` anomaly event is added [backend/app/services/analysis/timeline_generator.py75-97](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L75-L97)
- **Rule Findings**: Appends all fired `rule_results` as events with `timestamp = None`. PostgreSQL sorts `NULL` timestamps last in ascending order, ensuring timed routing events appear first followed by untimed analytical findings [backend/app/services/analysis/timeline_generator.py99-107](https://github.com/internkid/ExpressGuard/blob/0b5cda1c/backend/app/services/analysis/timeline_generator.py#L99-L107)

Sources: `backend/app/services/analysis/timeline_generator.py`

---

## 4. Architecture & Data Flow Diagrams

### Diagram 1: Ingestion Pipeline Data Flow (Natural Language Space to Code Entity Space)

This diagram maps high-level ingestion concepts to their concrete Python implementations in `eml_parser.py` and `ingestion_service.py`.

```

```

Sources: `backend/app/services/ingestion/eml_parser.py`, `backend/app/services/ingestion/ingestion_service.py`

---

### Diagram 2: Timeline Generation & Audit Mapping

This diagram illustrates how raw email metadata and rule outputs are synthesized into timeline events and audit records via `timeline_generator.py` and `ingestion_service.py`.

```

```

Sources: `backend/app/services/analysis/timeline_generator.py`, `backend/app/services/ingestion/ingestion_service.py`