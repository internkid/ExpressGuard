# Express-Guard — Claude Context

## 1. Project Overview & Architecture

Express-Guard is a defensive email-security platform for phishing/BEC detection, header and attachment forensics, behavioral sender anomaly detection, and auditable analysis reports. It is not an offensive security tool.

### Core stack

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS.
- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, PostgreSQL, Alembic.
- **Security/runtime:** JWT bearer authentication, SlowAPI rate limiting, CORS, sanitized logging.
- **Reports:** ReportLab PDF and structured TXT exports.
- **ML:** `sentence-transformers`, PyTorch, NumPy; CPU-first deployment is supported.

### Layout

```text
/
├── backend/
│   ├── app/
│   │   ├── api/                  # auth, ingestion, analyses, rules, users
│   │   ├── core/                 # settings, DB, security, limiter
│   │   ├── models/               # SQLAlchemy models and custom ML weights
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   └── services/
│   │       ├── analysis/         # rules, scoring, timelines
│   │       ├── behavior/         # embeddings and sender profiles
│   │       └── ingestion/        # EML parsing and persistence
│   ├── alembic/                  # migrations
│   └── requirements.txt
├── frontend/src/                 # React application
├── convert_and_ingest_enron.py   # CSV → EML → database batch pipeline
├── train_behavioral_model.py     # Sentence-Transformers fine-tuning
├── bec_test_v2.eml               # BEC test fixture
├── enron_eml_files/              # generated EML corpus
└── docker-compose.yml             # PostgreSQL 17
```

## 2. Ingestion & Dataset Pipeline

### Production EML flow

1. `POST /api/ingestion/eml` accepts one `.eml` upload.
2. `backend/app/services/ingestion/eml_parser.py` parses headers, body, URLs, Received hops, authentication headers, and attachments.
3. `ingestion_service.ingest_eml()` deduplicates by `(user_id, sha256)`, runs rules, evaluates sender behavior once, and persists:
   - `Analysis`
   - `EmailMetadata`
   - `Finding`
   - `URL`
   - `Attachment`
   - `ReceivedHop`
   - `TimelineEvent`
   - `AuditEvent` for rule failures
4. Analysis data is committed to PostgreSQL.

`EmailMetadata.body_text` is nullable `Text`. `SenderProfile.sender_email` is unique; sender display names are normalized with `email.utils.parseaddr`.

### Enron batch corpus

`convert_and_ingest_enron.py`:

- Reads root `emails.csv` with `csv.DictReader`.
- Raises the CSV field limit safely for large raw RFC 822 messages.
- Extracts the `message` column and writes numbered files to `enron_eml_files/`.
- Defaults to `MAX_EMAILS = 500`; override with `--max-emails`.
- Ingests each generated EML using `SessionLocal()` and `ingest_eml(..., user_id=1)`.
- Rolls back and reports individual failures without stopping the batch.

The resulting `EmailMetadata` and `Analysis` rows are the behavioral training corpus. Existing generated EML files are fixtures/output, not application source.

### Synthetic and edge-case harness

Use `bec_test_v2.eml` and the root `phishing_test*.eml` fixtures to exercise BEC language, suspicious URLs, auth-header gaps, attachment risks, obfuscation, macros, timestamps, IPv6/multihop headers, and frontend/report regressions. Upload through the authenticated EML endpoint or use the batch utility for corpus ingestion.

## 3. Behavioral AI/ML Model & Fine-Tuning Pipeline

### Base and fine-tuned models

- Base model: `all-MiniLM-L6-v2` from `sentence-transformers`.
- Fine-tuning entrypoint: `train_behavioral_model.py`.
- Fine-tuning uses Hugging Face `Dataset` columns `anchor` and `positive`, `MultipleNegativesRankingLoss`, and `SentenceTransformerTrainer`.
- CPU configuration: `SentenceTransformer(..., device="cpu")`, `use_cpu=True`, `per_device_train_batch_size=16`, `dataloader_num_workers=0`, `warmup_steps=10`, three epochs.
- PyTorch is limited to four CPU threads with `torch.set_num_threads(4)`.
- Saved weights: `backend/app/models/custom_minilm_v1/`.

### Production embedding integration

`backend/app/services/behavior/embedding_service.py`:

- Checks `backend/app/models/custom_minilm_v1/`.
- Loads that local model on CPU when present; otherwise falls back to `all-MiniLM-L6-v2`.
- Caches the `SentenceTransformer` singleton in `_MODEL`.
- Sets `torch.set_num_threads(4)`.
- Limits input to 256 model tokens, supports batch embedding, normalized vectors, and optional int8 encoding.
- Logs whether the fine-tuned or fallback model was loaded.

### Behavioral scoring

`sender_profile_service.py` normalizes the sender address, embeds the message body, compares it with the sender centroid using cosine similarity, and updates the centroid with an EMA-style update. Scoring begins after eight observations. The base deviation threshold is `0.75`, dynamically relaxed for small observation counts; a similarity below the effective threshold creates `BEHAVIORAL_DEVIATION`.

## 4. Current Completed Status & Recent Hardening (Chunk 7)

- Analysis API preserves the raw database primary key for API calls and exposes `display_number` for user-facing detail views.
- `AnalysisDetail.tsx` uses the friendly display number while retaining the raw ID for findings, audit, PDF, TXT, and other API requests.
- The dashboard row and `App.tsx` top-level header currently still render raw `analysis.id`; wire them to `display_number` if consistent friendly numbering is required across every view.
- Report engine:
  - `GET /api/analyses/{id}/report?format=pdf`
  - `GET /api/analyses/{id}/report?format=txt`
  - PDF uses ReportLab, wrapped `Paragraph` cells, explicit widths, risk colors, metadata, findings, URL, and attachment forensic tables.
  - TXT is a terminal/email-friendly evidence summary.
- Security hardening:
  - EML ingestion is limited to `10/minute`.
  - Login is limited to `5/minute`.
  - Sensitive log filters redact bearer tokens, credentials, and EML body fields.
  - Analysis subresource routes verify ownership through `_get_owned_analysis`.
- Active forensic layers include SPF/DKIM/DMARC authentication-header checks, suspicious URL intelligence, attachment extension/active-content rules, Received-hop/timeline analysis, and behavioral anomaly scoring.

## 5. Key Command Palette & Execution Workflows

Run commands from `D:\Minor\express-guard`. Activate the virtual environment first when using Python:

```powershell
.venv\Scripts\Activate.ps1
```

### Database

```powershell
docker compose up -d postgres
```

Configure `.env` with at least `DATABASE_URL` (PostgreSQL), `JWT_SECRET_KEY`, and optional `CORS_ORIGINS`. Apply migrations with the repository's Alembic configuration:

```powershell
alembic -c backend\alembic.ini upgrade head
```

### Backend

```powershell
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Health check:

```powershell
curl.exe http://127.0.0.1:8000/health
```

### Frontend

```powershell
Set-Location frontend
npm run dev
```

Production validation:

```powershell
npm run build
npm run lint
```

### Fine-tuning

The script queries `EmailMetadata.body_text` joined to `Analysis`, groups low/safe samples versus scores above 20, trains on CPU, and writes local weights:

```powershell
Set-Location D:\Minor\express-guard
.venv\Scripts\python.exe train_behavioral_model.py
```

### Enron conversion and ingestion

```powershell
.venv\Scripts\python.exe convert_and_ingest_enron.py --max-emails 100 --user-id 1
```

### Authenticated API smoke test

Replace placeholders with a real registered user:

```powershell
$r = curl.exe -s -X POST http://127.0.0.1:8000/api/auth/login -H "Content-Type: application/json" -d '{"email":"USER_EMAIL","password":"USER_PASSWORD"}'; $token = ($r | ConvertFrom-Json).access_token; curl.exe -s -H "Authorization: Bearer $token" -F "file=@bec_test_v2.eml" http://127.0.0.1:8000/api/ingestion/eml
```

Report downloads use the returned numeric `analysis_id`:

```powershell
curl.exe -L -H "Authorization: Bearer $token" "http://127.0.0.1:8000/api/analyses/ANALYSIS_ID/report?format=pdf" -o analysis.pdf; curl.exe -L -H "Authorization: Bearer $token" "http://127.0.0.1:8000/api/analyses/ANALYSIS_ID/report?format=txt" -o analysis.txt
```

### Operational invariants

- Never expose or replace raw analysis IDs used by API routes, exports, or database relationships.
- Keep sender-profile writes transactional and rollback the session after ingestion failures.
- Do not log raw EML bodies, authorization headers, passwords, tokens, or credentials.
- Keep CPU thread and DataLoader worker limits for the target Intel U-series Windows environment.
- Treat generated corpus files and local model weights as data artifacts; do not add secrets or credentials to source control.
