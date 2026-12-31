# EnterpriseIQ: Secure Enterprise AI Knowledge Platform

[![Tests](https://github.com/praveenb-Solution/enterpriseiq-ai-knowledge-platform/actions/workflows/tests.yml/badge.svg)](https://github.com/praveenb-Solution/enterpriseiq-ai-knowledge-platform/actions/workflows/tests.yml)

**Status:** All 13 phases are finished. People get answers with sources from documents they may read, and admins have a dashboard and an activity log. GitHub runs every test after each push, and starts the whole app with Docker.

![The home page, with a policy page lifted out of a stack of documents](docs/screenshots/home.png)

## Overview

EnterpriseIQ lets people ask questions about their organization's documents and get answers with sources, limited to the documents they may open. It is a personal portfolio project. All companies and documents in it are invented.

## Same question, different permissions

Victor works in the warehouse. Maya works in finance and may read the salary file. Both ask what the operations director earns.

| Victor: not allowed to read the file | Maya: allowed to read the file |
| --- | --- |
| ![The app tells Victor there is not enough information](docs/screenshots/same-question-without-access.png) | ![The app answers Maya and names the source](docs/screenshots/same-question-with-access.png) |

The permission check is part of the search, so the AI model never receives the file when Victor asks. The company, people and salaries are invented.

Every answer opens the passage it came from:

![An answer with its source passage open](docs/screenshots/answer-with-source.png)

Admins choose who may read each document:

![The Documents page](docs/screenshots/documents.png)

## Business problem

Employees lose time searching policies, PDFs and shared folders. General AI tools can guess an answer, or reveal a document to someone who should not see it.

## Solution

- Answers only from the organization's own documents, with citations
- Permissions applied before any text reaches the AI model
- A clear "not enough information" reply when the documents have no answer
- Runs on one computer with free, open-source software

## Progress

- [x] Phase 0: Environment and repository
- [x] Phase 1: Architecture and foundation
- [x] Phase 2: Database and data models
- [x] Phase 3: Authentication and authorization
- [x] Phase 4: Multi-tenant organizations
- [x] Phase 5: Document ingestion
- [x] Phase 6: Embeddings and vector search
- [x] Phase 7: RAG with a local model
- [x] Phase 8: Chat interface
- [x] Phase 9: Security and audit logging
- [x] Phase 10: Admin dashboard
- [x] Phase 11: Testing and CI
- [x] Phase 12: Docker
- [x] Phase 13: Demo and final documentation

See [docs/roadmap.md](docs/roadmap.md) for what finishes each phase.

## Features implemented

- REST API with a health check at `/api/v1/health`
- Automatic API documentation at `/api/docs`
- PostgreSQL with pgvector in Docker, and a readiness check at `/api/v1/health/ready`
- Tables for organizations, users, documents, vectors, conversations and audit logs, with migrations
- Interactive 3D home page that shows how answers, sources and locked files work, made with CSS only
- The whole app starts with one Docker command, with security headers and without administrator rights
- Five browser tests that click through the app: upload, ask, share, stop sharing, reset a password, and every page on a phone
- Dashboard for admins: questions each day, answered or refused, reply time, ratings and document status, all counted from the database
- A test with 12 instructions hidden in a document: the AI obeyed none of them in 36 tries ([results](docs/evaluation/attack-results.md))
- Activity page for admins: sign-ins, invitations, role changes, uploads, sharing, downloads and deletions
- Limits on wrong passwords, reset emails, new accounts and questions
- Password reset with a one-time link by email, which signs the person out everywhere
- An invented demo company, created with one command
- Chat page: ask, open the passage behind an answer, copy, give feedback and return to old conversations
- Private conversations, with sources that disappear when access ends
- Answers from a local AI model, with sources checked by the program and a refusal when the passages hold no answer
- An answer quality test: 31 of 37 questions answered correctly, and all 8 questions without an answer refused ([results](docs/evaluation/answer-results.md))
- A search quality test with nine invented documents: for 34 of 37 questions, the right passage was in the top three ([results](docs/evaluation/retrieval-results.md))
- Search by meaning through the API, limited to the documents each person may read
- A vector for each passage, made on this computer by a local model
- Documents page: drag and drop upload, live processing status, search by file name and sharing
- Document details with download, processing again and delete
- Document permissions: admins only, chosen people, or the whole organization
- Text extraction from PDF, DOCX and TXT, with page numbers and clear errors for damaged, locked or empty files
- People page: invitations by one-time link, role changes and removing people
- Switching between organizations, with a different role in each
- Tests that check every organization endpoint against people from another organization
- Registration and sign-in pages
- Registration and sign-in through the API, with Argon2 password hashes and 15-minute access tokens
- Sessions that last up to 7 days, with refresh tokens that work once and sign-out
- Role checks: admins can list members, members cannot, and outsiders see nothing
- Landing page that shows whether the API is running, in light and dark themes

## Technology stack

| Part | Technology |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Recharts |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL with pgvector |
| AI | Ollama, Sentence Transformers |
| Tests | Pytest, Vitest, Playwright |
| Delivery | Docker, GitHub Actions |

## Architecture

```mermaid
flowchart LR
    U[Person in a browser] --> W[React website]
    W --> A[FastAPI application]
    A --> D[(PostgreSQL with pgvector)]
    A --> F[Uploaded files]
    A --> E[Sentence Transformers: text to vectors]
    A --> O[Ollama: local AI model]
```

Read [how an answer is made](docs/architecture/rag-pipeline.md), the [full architecture](docs/architecture/system-architecture.md) and the [reasons behind each decision](docs/decisions).

## System requirements

Git, GitHub CLI, Python 3.13, Node.js 22 or newer, Docker Desktop and Ollama, with about 7 GB free for the AI model. To check your computer:

```bash
bash infrastructure/scripts/check_env.sh
```

## Quick start with Docker

You need Docker Desktop and [Ollama](https://ollama.com).

1. Copy `.env.example` to `.env` and set `POSTGRES_PASSWORD` and `JWT_SECRET` to long random values. `openssl rand -hex 32` prints one.
2. Download the two AI models once, start the app and create an invented company:

```bash
ollama pull granite4.1:8b
docker compose --profile app up -d --build --wait
docker compose --profile app exec api python -m scripts.get_model
docker compose --profile app exec api python -m scripts.make_demo
```

Open http://localhost:8080 and sign in with the details that the last command prints. The [Docker guide](docs/operations/docker.md) explains stopping, backups and common problems.

## Installation for development

1. Copy `.env.example` to `.env` and set `POSTGRES_PASSWORD` and `JWT_SECRET` to long random values. `python3.13 -c "import secrets; print(secrets.token_hex(32))"` prints one.
2. Open Docker Desktop and start the database and the test mailbox from the main folder:

```bash
docker compose up -d --wait
```

3. Start the API:

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
alembic upgrade head
python -m scripts.get_model
ollama pull granite4.1:8b
uvicorn app.main:app --reload
```

Open http://localhost:8000/api/docs. `alembic upgrade head` creates or updates the tables. `scripts.get_model` downloads the search model once, from Hugging Face into `models_cache`. `ollama pull` downloads the model that writes answers, and `python -m scripts.check_model` tests it. After changing the search model or passage size, run `python -m scripts.reindex`. Run the tests with `python -m pytest`, which uses a separate test database, and check the code with `ruff check .`.

In a second terminal, start the website:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. To fill the app with an invented company, run `python -m scripts.make_demo` in the backend folder. It prints the sign-in details. Emails from the app appear at http://localhost:8025 and never leave your computer. `npm run screenshots` takes the pictures above again. Check the code with `npm test`, `npm run lint` and `npm run build`. `npm run test:browser` clicks through the app in Google Chrome. It needs only the database, and uses its own empty one.

## Guides

- [Case study](docs/demo/technical-case-study.md): the problem, the decisions, the results and what went wrong
- [Demo script](docs/demo/customer-demo-script.md): 12 minutes, with the questions people ask
- [Success criteria](docs/demo/poc-success-criteria.md): how a test with a real customer could be judged
- [Security overview](docs/security/security-overview.md): the risks, the protection and what is still open
- [Docker guide](docs/operations/docker.md) and [troubleshooting](docs/operations/troubleshooting.md)

## Known limitations

Emails go to a test mailbox until a real mail server is set in `.env`. Invitation links must be sent by hand. The Super Admin role has no features yet. Audit records are never deleted. Uploaded files are not scanned for viruses, and scanned pages are not supported. Processing runs inside the API program, so only one copy of it can run at a time. The search model works best in English. Each question is answered on its own, without remembering earlier ones. The search and the answers were measured only on a small set of invented documents.

## Contributing

This is a personal project. Issues and suggestions are welcome.

## License

[MIT](LICENSE)
