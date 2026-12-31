# Changelog

## Unreleased

### Phase 13: Demo and final documentation

- Added a demo script, a case study and success criteria for a customer test
- Added a description of how an answer is made, and a troubleshooting page

### Phase 12: Docker

- Added Docker images for the website and the API, started with one command
- Added security headers, a Docker guide with backups, and a Docker check on GitHub

### Phase 11: Full testing and automatic checks

- Added browser tests, and GitHub runs all tests after each push
- Added a weekly check for known problems in packages

### Phase 10: Admin dashboard

- Added a dashboard with charts and totals for 7, 30 or 90 days

### Phase 9: Security and audit logging

- Added password reset by email, with a local test mailbox
- Added limits on password guessing, reset emails, new accounts and questions
- Added an audit log and an Activity page for admins
- Added a test with instructions hidden in documents, and a security overview

### Phase 8: Chat interface

- Added private saved conversations with sources and feedback
- Added the chat page with source previews, copying, feedback and history
- Redesigned every page with a 3D paper look, for light and dark mode and for phones
- Added an invented demo company and a script that takes the README screenshots

### Phase 7: RAG with a local model

- Added answers from a local model through Ollama, with checked sources and refusals
- Added a script that measures the answers and compares models

### Phase 6: Embeddings and vector search

- Added a local embedding model, a vector for each passage and a script to update old documents
- Added search by meaning, with permissions checked inside the database query
- Added six sample documents, 45 test questions and a script that measures the search quality
- Added the document title to each vector, because it did best in the test
- Fixed the search model contacting huggingface.co while loading, and added a script that checks it

### Phase 5: Document ingestion

- Added text extraction, text cleaning, splitting into passages and sample documents
- Added document upload, permissions, background processing, retry, download and delete
- Added the Documents page and document details page

### Phase 4: Multi-tenant organizations

- Added invitations, member management and organization isolation tests
- Added the People page, invitation page and organization switching

### Phase 3: Authentication and authorization

- Added registration, sign-in, password hashing and access tokens
- Added rotating refresh tokens, sign-out and organization role checks
- Added registration, sign-in and dashboard pages

### Phase 2: Database and data models

- Added PostgreSQL with pgvector, SQLAlchemy and a readiness check
- Added nine tables, Alembic migrations and tests in a separate database

### Phase 1: Architecture and foundation

- Added the FastAPI application, health check and first tests
- Added the React website with a landing page, API status and tests
- Documented the architecture, data design and five decisions
- Added Ruff to check the Python code

### Phase 0: Environment and repository preparation

- Created the project structure, README, roadmap, license and environment template
- Added `infrastructure/scripts/check_env.sh`, which reports missing tools
