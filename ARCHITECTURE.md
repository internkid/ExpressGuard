# Architecture and Implementation Details

[Back to the README](../README.md)

## Contents

1. [Backend Infrastructure](#1-backend-infrastructure)
2. [Authentication and User Management](#2-authentication-and-user-management)
3. [Email Ingestion](#3-email-ingestion)
4. [Rules and Behavioral Analysis](#4-rules-and-behavioral-analysis)
5. [Data Model](#5-data-model)
6. [Database Migrations](#6-database-migrations)
7. [Tooling and Repository Notes](#7-tooling-and-repository-notes)

## 1. Backend Infrastructure

The application is assembled in `backend/app/main.py`, which mounts the user, auth, ingestion, analyses, and rules routers and seeds the rule catalog on startup.

### Module Dependencies

```mermaid
flowchart TD
    Main[backend/app/main.py] --> Core[backend/app/core/]
    Main --> API[API routers]
    Core --> Config[Configuration]
    Core --> Database[Database engine and sessions]
    Core --> Security[Security and middleware]
    API --> Ingestion[Ingestion services]
    API --> Analysis[Analysis services]
    Ingestion --> Models[SQLAlchemy models]
    Analysis --> Models
    Models --> DB[(PostgreSQL)]
```

### Request Handling

```mermaid
flowchart TD
    Request[HTTP request] --> Middleware[CORS and rate-limiting middleware]
    Middleware --> Validation{Request validation}
    Validation -->|Valid| Router[Registered API router]
    Validation -->|Invalid| ValidationError[422 JSON validation response]
    Router --> Handler[Endpoint handler]
    Handler -->|Unhandled exception| GlobalError[Global exception handler]
    GlobalError --> Log[Log stack trace]
    GlobalError --> ServerError[500 JSON response]
    Handler -->|Handled successfully| Response[API response]
```

### Configuration

Settings are loaded with Pydantic `BaseSettings` from environment variables and `.env`.

```mermaid
flowchart TD
    Env[Environment variables and .env] --> Settings[Pydantic Settings]
    Settings --> DBURL[database_url]
    Settings --> JWT[jwt_secret_key]
    Settings --> CORS[cors_origins]
    CORS --> Parse[CORS origins list]
    DBURL --> Database[Database configuration]
    JWT --> Security[JWT security functions]
    Parse --> Middleware[CORS middleware]
```

### Database Sessions and Logging

- The engine uses `pool_pre_ping=True` to avoid stale connections.
- `get_db()` yields a session per request and always closes it.
- `SensitiveDataFilter` redacts sensitive values from application and Uvicorn logs.

## 2. Authentication and User Management

```mermaid
flowchart TD
    Credentials[Authentication credentials] --> Login[Authentication endpoint]
    Login --> Verify[Verify password]
    Verify -->|Valid| Issue[Issue JWT]
    Verify -->|Invalid| Reject[Authentication failure]
    Issue --> Sign[Sign token with HS256]
    Sign --> Token[JWT bearer token]
    Token --> Request[Subsequent API request]
    Request --> Decode[Validate and decode JWT]
    Decode -->|Valid| Access[Authenticated request]
    Decode -->|Invalid| RejectRequest[Reject request]
```

- Email addresses are normalized to lowercase, validated, and limited to 254 characters.
- Passwords must be 8 to 128 characters.
- Requesting another user's profile returns `404 Not Found`, which avoids revealing whether the ID exists.

```mermaid
flowchart TD
    Input[User creation or profile request] --> Validate[Validate and sanitize user input]
    Validate --> Create[User account stored in PostgreSQL]
    Request["GET /api/users/{user_id}"] --> Token[Read current_user_id from bearer token]
    Token --> Compare{Requested user_id matches current_user_id?}
    Compare -->|Yes| Own[Return requested user's profile]
    Compare -->|No| NotFound[Return 404 Not Found]
```

## 3. Email Ingestion

### Parsing

`eml_parser.py` converts raw bytes into structured data.

| Concern | Behavior |
| --- | --- |
| Size limits | 10 MB per EML file, 5 MB of text scanned |
| Hashing | SHA-256 for the message and for each attachment |
| Dates | Stored as naive UTC, independent of host timezone |
| Body | `text/plain` and `text/html` parts, excluding attachments |
| URLs | HTTP/HTTPS, normalized and deduplicated |
| Routing | `Received` headers parsed into hops with delays |

### Persistence

`ingestion_service.py` returns the existing analysis if the same user has already uploaded the message. Otherwise it enriches URLs, runs rules and behavioral analysis, scores the result, and commits all records in one transaction.

### Timeline

- Records ingestion and each routing hop.
- Flags hop delays of 3600 seconds or more.
- Flags a `Date` header that differs from the first hop by more than 3600 seconds.
- Adds rule findings without timestamps, so they sort after timed events.

## 4. Rules and Behavioral Analysis

### Scoring Flow

```mermaid
flowchart TD
    Email[Raw RFC 822 EML] --> Ingest[Ingestion and MIME parsing]
    Ingest --> Structures[Normalized email structures]
    Structures --> Rules[Rule evaluation]
    Structures --> Behavior[Sender behavior analysis]
    Rules --> Score[Risk scoring and risk band]
    Behavior --> Score
    Score --> Timeline[Timeline event generation]
    Timeline --> Persist[Transactional persistence]
    Persist --> DB[(PostgreSQL)]
```

### Behavioral Analysis

- Email body text is embedded with `custom_minilm_v1`, falling back to `all-MiniLM-L6-v2`.
- Each user has isolated sender profiles holding an Exponential Moving Average centroid.
- Cosine similarity below the threshold (base value `0.75`) produces a `BEHAVIORAL_DEVIATION` finding.
- Behavioral analysis errors are recorded as audit events and do not fail ingestion.

## 5. Data Model

```mermaid
erDiagram
    USERS ||--o{ ANALYSES : owns
    USERS ||--o{ SENDER_PROFILES : owns
    ANALYSES ||--|| EMAIL_METADATA : has
    ANALYSES ||--o{ FINDINGS : produces
    ANALYSES ||--o{ ATTACHMENTS : contains
    ANALYSES ||--o{ RECEIVED_HOPS : records
    ANALYSES ||--o{ URLS : contains
    ANALYSES ||--o{ TIMELINE_EVENTS : has
    ANALYSES o|--o{ AUDIT_EVENTS : links
    ANALYSES {
        int id PK
        int user_id FK
        string sha256
        int score
        string risk_band
    }
    EMAIL_METADATA {
        int analysis_id FK
        string from_addr
        string subject
        text body_text
    }
    FINDINGS {
        int analysis_id FK
        string code
        string category
        int severity
    }
    ATTACHMENTS {
        int analysis_id FK
        string filename
        string sha256
    }
    RECEIVED_HOPS {
        int analysis_id FK
        int hop_index
        float delay_seconds
    }
    SENDER_PROFILES {
        int user_id FK
        string sender_email
        int observation_count
    }
    AUDIT_EVENTS {
        int analysis_id FK
        string action
        string actor
    }
```

A separate `Rule` table holds the rule catalog. Message hashes and sender profiles are unique per user, not globally.

## 6. Database Migrations

```mermaid
flowchart TD
    Models[SQLAlchemy declarative models] --> Metadata[Base.metadata]
    Metadata --> Env[backend/alembic/env.py]
    Env --> Offline[Offline migration script generation]
    Env --> Online[Online transactional connection]
    Online --> PostgreSQL[(PostgreSQL)]
```

| Revision | Change |
| --- | --- |
| `89eb793c048e` | Makes analysis hashes unique per user |
| `26fddc8bb2d8` | Adds email body text and sender profiles |
| `7c2f1a9d4e6b` | Scopes sender profiles by user |

## 7. Tooling and Repository Notes

- `convert_and_ingest_enron.py` converts an Enron CSV dataset into `.eml` files and ingests them. A failed file is rolled back without stopping the batch.
- `.gitignore` excludes environment files, private keys, the generated corpus, and local model weights.
- Fine-tuned weights are not committed. Without them, the fallback model is used.
