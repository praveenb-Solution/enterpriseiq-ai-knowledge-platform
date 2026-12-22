# EnterpriseIQ: Secure Enterprise AI Knowledge Platform

**Status:** Phase 0 of 13. The repository is set up. There is no application to run yet.

## Overview

EnterpriseIQ will let people ask questions about their organization's documents and get answers with sources, limited to the documents they may open. It is a personal portfolio project. All companies and documents in it are invented.

## Business problem

Employees lose time searching policies, PDFs and shared folders. General AI tools can guess an answer, or reveal a document to someone who should not see it.

## Planned solution

- Answers only from the organization's own documents, with citations
- Permissions applied before any text reaches the AI model
- A clear "not enough information" reply when the documents have no answer
- Runs on one computer with free, open-source software

## Progress

- [x] Phase 0: Environment and repository
- [ ] Phase 1: Architecture and foundation
- [ ] Phase 2: Database and data models
- [ ] Phase 3: Authentication and authorization
- [ ] Phase 4: Multi-tenant organizations
- [ ] Phase 5: Document ingestion
- [ ] Phase 6: Embeddings and vector search
- [ ] Phase 7: RAG with a local model
- [ ] Phase 8: Chat interface
- [ ] Phase 9: Security and audit logging
- [ ] Phase 10: Admin dashboard
- [ ] Phase 11: Testing and CI
- [ ] Phase 12: Docker
- [ ] Phase 13: Demo and final documentation

See [docs/roadmap.md](docs/roadmap.md) for what finishes each phase.

## Features implemented

None yet.

## Technology stack (planned)

| Part | Technology |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL with pgvector |
| AI | Ollama, Sentence Transformers |
| Tests | Pytest, Vitest, Playwright |
| Delivery | Docker, GitHub Actions |

## Architecture

The architecture and its diagram are Phase 1.

## System requirements

Git, GitHub CLI, Python 3.13, Node.js 22 or newer, and Docker Desktop. Ollama is needed from Phase 7. To check your computer:

```bash
bash infrastructure/scripts/check_env.sh
```

## Installation, configuration and running locally

Added as each part is built. Settings will be documented in [.env.example](.env.example).

## API, database, testing, security, screenshots and demo

Each section is written in the phase that builds it: API in Phase 1, database in Phase 2, security from Phase 3, screenshots from Phase 8 and the demo in Phase 13.

## Known limitations

There is no working application yet.

## Contributing

This is a personal project. Issues and suggestions are welcome.

## License

[MIT](LICENSE)
