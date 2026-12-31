# Troubleshooting

For problems with the app in Docker, see the [Docker guide](docker.md#problems). This page covers daily development and questions about answers.

## Starting

| What you see | Reason | What to do |
| --- | --- | --- |
| `Connection refused` and port 5433 | The database is not running | Open Docker Desktop, then `docker compose up -d --wait` |
| "API is not running" on the home page | The API is closed | Start it in `backend` with `uvicorn app.main:app --reload` |
| `Address already in use` | An old copy still runs | `lsof -i :8000` shows it. Stop that program |
| `No module named …` | The wrong Python environment is active | `source backend/.venv/bin/activate` |
| `relation … does not exist` | The database tables are old | In `backend`: `alembic upgrade head` |

## Documents

| What you see | Reason | What to do |
| --- | --- | --- |
| "No text was found." | The pages are pictures | Scans are not supported. Use a file with real text |
| "The PDF is password-protected." | The file is locked | Save a copy without a password |
| "The search model is not installed." | `models_cache` is empty | In `backend`: `python -m scripts.get_model`, then process the document again |

## Answers

| What you see | Reason | What to do |
| --- | --- | --- |
| "There is not enough information" | The person may not read the document, it is not ready, or the words are too different | Check the organization, **Sharing** and the status. Then try other words |
| "The AI model is not running." | Ollama is closed | Open Ollama |
| "The AI model is not installed." | The model was never downloaded | `ollama pull granite4.1:8b` |
| The first answer is slow | The model is being loaded | Ask one question before a demo |
| An answer is wrong | The model misread a passage | Open the source, and give a thumbs down |

## Accounts

| What you see | Reason | What to do |
| --- | --- | --- |
| No reset email in Gmail | Emails stay on this computer | Open http://localhost:8025 |
| No **Dashboard** link | Only admins have it | Sign in as an admin |
| The demo password is unknown | It is new each time the demo company is made | Read `storage/demo-login.json` |

## Finding the reason

1. Is the API ready? http://localhost:8000/api/v1/health/ready, or port 8080 in Docker.
2. Read the last lines in the window of the API, or run `docker compose --profile app logs api --tail 50`.
3. Try it with the invented company. If it works there, the reason is in the document or its permissions.
