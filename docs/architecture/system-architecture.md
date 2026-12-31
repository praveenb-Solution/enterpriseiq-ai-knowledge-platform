# System architecture

How the parts work together. [How an answer is made](rag-pipeline.md) explains the AI steps in detail.

## The main parts

```mermaid
flowchart LR
    U[Person in a browser] --> W[React website]
    W --> A[FastAPI application]
    A --> D[(PostgreSQL with pgvector)]
    A --> F[Uploaded files]
    A --> E[Sentence Transformers: text to vectors]
    A --> O[Ollama: local AI model]
```

Only the API talks to the database, files and AI model. The website never does.

## How a question is answered

```mermaid
flowchart TD
    Q[Question] --> S[Check sign-in and organization]
    S --> V[Turn the question into a vector]
    V --> R[Search only passages this person may read]
    R --> C{Any passages?}
    C -- No --> N[Say there is not enough information]
    C -- Yes --> L[Ask the local model, using only those passages]
    L --> K{Answer found, and every source exists?}
    K -- No --> N
    K -- Yes --> P[Show the answer and its sources]
```

## How a document is processed

```mermaid
stateDiagram-v2
    [*] --> uploaded: type and size are valid
    uploaded --> processing
    processing --> ready: text, passages and vectors saved
    processing --> failed: error saved and shown
    failed --> processing: person tries again
    ready --> [*]
```

A duplicate upload is found by its SHA-256 fingerprint. Processing a document again replaces its passages, so nothing is stored twice.

## Data

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ MEMBERSHIPS : has
    USERS ||--o{ MEMBERSHIPS : has
    ORGANIZATIONS ||--o{ INVITATIONS : sends
    USERS ||--o{ REFRESH_TOKENS : "stays signed in with"
    ORGANIZATIONS ||--o{ DOCUMENTS : owns
    DOCUMENTS ||--o{ DOCUMENT_PERMISSIONS : allows
    USERS ||--o{ DOCUMENT_PERMISSIONS : receives
    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : contains
    ORGANIZATIONS ||--o{ CONVERSATIONS : owns
    USERS ||--o{ CONVERSATIONS : starts
    CONVERSATIONS ||--o{ MESSAGES : contains
    MESSAGES ||--o{ MESSAGE_SOURCES : cites
    DOCUMENTS ||--o{ MESSAGE_SOURCES : "is cited in"
    ORGANIZATIONS ||--o{ AUDIT_LOGS : records
```

A person can belong to several organizations, with a different role in each.

## Roles

| Role | Can do |
| --- | --- |
| Super Admin | Nothing yet. Planned: manage organizations, without reading their documents |
| Organization Admin | Manage people, documents and settings in one organization |
| Member | Ask questions and use the documents they may read |

## API groups

| Address | Purpose | Phase |
| --- | --- | --- |
| `/api/v1/health` | Is the API running? | 1 |
| `/api/v1/auth` | Register, sign in, refresh, sign out, reset the password | 3 and 9 |
| `/api/v1/organizations` | Organizations and members | 4 |
| `/api/v1/organizations/{id}/documents` | Upload, list, delete, process again | 5 |
| `/api/v1/organizations/{id}/search` | Find passages by meaning | 6 |
| `/api/v1/organizations/{id}/ask` | Answer a question with sources | 7 |
| `/api/v1/organizations/{id}/conversations` | Questions, history and feedback | 8 |
| `/api/v1/organizations/{id}/audit-log` | Who did what, for admins | 9 |
| `/api/v1/organizations/{id}/analytics` | Admin dashboard numbers | 10 |
