# Running the app with Docker

## What starts

| Container | Job | Address |
| --- | --- | --- |
| `web` | nginx: sends the website, and passes `/api` on to the API | http://localhost:8080 |
| `api` | The API. Updates the database tables first | only through `web` |
| `db` | PostgreSQL with pgvector | 127.0.0.1:5433 |
| `mail` | Test mailbox, catches every email | http://localhost:8025 |

Ollama runs outside Docker, because it is much faster with the graphics chip of a Mac. Only this computer can open these addresses.

## Daily commands

```bash
docker compose --profile app up -d --build --wait   # start, or update after a change
docker compose --profile app logs api --tail 50     # see what the API says
docker compose --profile app stop api web           # stop the app, keep the database
```

Do not run the API in Docker and in a terminal at the same time. They share the database and the documents, and only one copy can process documents.

`docker compose down` keeps your data. **`docker compose down -v` deletes the database.**

## Backup

Accounts, permissions and answers are in the database. The files are in `storage`. Both are needed.

```bash
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > storage/backup.sql
tar czf ~/enterpriseiq-backup.tgz storage
```

The backup holds private documents, so keep it in a safe place.

To restore it, put the `storage` folder back and load the backup into a new database. The old one stays, in case something goes wrong:

```bash
docker compose exec -T db sh -c 'createdb -U "$POSTGRES_USER" enterpriseiq_restored'
docker compose exec -T db sh -c 'psql -q -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" enterpriseiq_restored' < storage/backup.sql
```

Then set `POSTGRES_DB=enterpriseiq_restored` in `.env`, and start the app again.

## Problems

| What you see | Reason | What to do |
| --- | --- | --- |
| `Cannot connect to the Docker daemon` | Docker is closed | Open Docker Desktop and wait a minute |
| `port is already allocated` | Another program uses 8080, 5433 or 8025 | Stop it. `lsof -i :8080` shows its name |
| "The AI model is not running." | Ollama is closed | Open Ollama |
| "The search model is not installed." | `models_cache` is empty | `docker compose --profile app exec api python -m scripts.get_model` |
| `Permission denied: '/project/storage/…'` on Linux | The container uses user number 1000 | `sudo chown -R 1000 storage models_cache` |
| Ollama is not found on Linux | It listens only to its own computer | Start it with `OLLAMA_HOST=0.0.0.0`, and close port 11434 in the firewall |

## Before real use on the internet

Put a server with https in front, and set `COOKIE_SECURE=true` and `WEBSITE_URL`. Without more settings, the limits for wrong passwords see all visitors as one address, because nginx sees only that server.
