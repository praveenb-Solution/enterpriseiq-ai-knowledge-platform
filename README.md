# EnterpriseIQ

**Ask your company's documents a question. Get an answer you can check, and only from files you're allowed to read.**

[![Tests](https://github.com/praveenb-Solution/enterpriseiq-ai-knowledge-platform/actions/workflows/tests.yml/badge.svg)](https://github.com/praveenb-Solution/enterpriseiq-ai-knowledge-platform/actions/workflows/tests.yml)

![The home page, with a policy page lifted out of a stack of documents](docs/screenshots/home.png)

## Why I built this

Think about the last time you needed a simple answer at work. How many vacation days carry over? What's the hotel limit in New York? The answer is in a PDF somewhere, and finding it takes longer than it should.

An AI chatbot sounds like the fix, but it creates two new problems. It can make up an answer that sounds right. And if it has read every file in the company, it can tell someone what their director earns.

I wanted to see if I could build an assistant that avoids both. EnterpriseIQ is the result. It's a personal project, and every company, person and document in it is invented.

## See it in one example

Victor works in the warehouse. Maya works in finance and is allowed to read the salary file. They both ask the same question: *what does the operations director earn?*

| Victor can't read the file | Maya can |
| --- | --- |
| ![The app tells Victor there is not enough information](docs/screenshots/same-question-without-access.png) | ![The app answers Maya and names the source](docs/screenshots/same-question-with-access.png) |

The app doesn't find the salary and then hide it from Victor. It never looks in that file for him, so the AI has nothing to give away.

Every answer also shows where it came from. Click the number, and the original passage opens:

![An answer with its source passage open](docs/screenshots/answer-with-source.png)

## How it works

1. **An admin uploads documents** and chooses who may read each one. PDF, Word and text files work.
2. **The app cuts each document into short passages** and stores what each one is about.
3. **Someone asks a question.** The app looks for the five closest passages, but only in files that person may read.
4. **An AI model writes the answer** using only those passages, and must say which one each sentence came from.
5. **The app checks the sources.** If the AI names a passage that doesn't exist, the answer is thrown away.
6. **If the answer isn't there, the app says so** instead of guessing.

Both AI models run on your own computer. No document is sent to an AI company, and there's no bill.

```mermaid
flowchart LR
    U[You, in a browser] --> W[Website: React]
    W --> A[API: FastAPI]
    A --> D[(PostgreSQL + pgvector)]
    A --> F[Uploaded files]
    A --> E[Search model]
    A --> O[Ollama: writes the answer]
```

Want the details? Read [how an answer is made](docs/architecture/rag-pipeline.md).

## Does it work?

I wrote 45 questions about nine invented documents and measured it:

| What I tested | Result |
| --- | --- |
| Correct answers, with the right source | 31 of 37 |
| Questions with no answer in the documents, correctly refused | 8 of 8 |
| Tricks hidden inside a document that the AI obeyed | 0 of 36 |
| Typical time to write an answer, on a MacBook Air | 5.2 seconds |

It isn't perfect. Of the six it missed, five were refused although the answer was there, and one was wrong. For a tool like this, I'd rather have it say "I don't know" too often than guess.

This is a small test with short documents, so real ones will give different numbers. You can read [every answer](docs/evaluation/answer-results.md), including the bad ones.

## What you can do with it

**As anyone in the company**
- Ask questions and open the source behind each answer
- Return to old conversations, which nobody else can read, not even an admin
- Rate answers with a thumbs up or down

**As an admin**
- Upload documents and share them with everyone, a few people, or only admins
- Invite people and change their roles
- See how the app is used on a dashboard, without seeing what people asked
- Check who shared, downloaded or deleted what

![The Documents page](docs/screenshots/documents.png)

Behind the scenes there are also password resets, limits on password guessing, and strict separation between organizations. The [security overview](docs/security/security-overview.md) covers the protection and what's still open.

## Try it yourself

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/), [Ollama](https://ollama.com) and about 7 GB of free space for the AI model.

**1. Get the code**

```bash
git clone https://github.com/praveenb-Solution/enterpriseiq-ai-knowledge-platform.git
cd enterpriseiq-ai-knowledge-platform
cp .env.example .env
```

**2. Set two secrets.** Open `.env` and fill in `POSTGRES_PASSWORD` and `JWT_SECRET`. Run this twice to get a random value for each:

```bash
openssl rand -hex 32
```

**3. Start it**

```bash
ollama pull granite4.1:8b
docker compose --profile app up -d --build --wait
docker compose --profile app exec api python -m scripts.get_model
docker compose --profile app exec api python -m scripts.make_demo
```

The last command creates the invented company and prints the sign-in details. Open http://localhost:8080, sign in as Victor and ask about the director's salary. Then try it as Maya.

Something not working? See [troubleshooting](docs/operations/troubleshooting.md) or the [Docker guide](docs/operations/docker.md).

## What it's built with

| Part | Tools |
| --- | --- |
| Website | React, TypeScript, Vite, Tailwind CSS, Recharts |
| API | Python, FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL with pgvector |
| AI | Ollama with granite4.1:8b, Sentence Transformers |
| Tests | Pytest, Vitest, Playwright |
| Running it | Docker, GitHub Actions |

I didn't use an AI framework such as LangChain. Each step is its own short file, which makes it easier to follow, test and explain. The reasons behind this and other choices are in [15 short decision notes](docs/decisions).

## What it can't do yet

- Read scanned pages
- Sign people in with a company account (SSO)
- Remember the previous question in a conversation
- Connect to SharePoint, Google Drive or other systems
- Scan uploads for viruses

It has only run on one computer, and I haven't tested it with many people at once. It also works best in English.

## Read more

- [Case study](docs/demo/technical-case-study.md): the decisions, the results and what didn't go as expected
- [Demo script](docs/demo/customer-demo-script.md): how I'd show this to a customer in 12 minutes
- [Success criteria](docs/demo/poc-success-criteria.md): how a company could decide if it's worth using
- [Architecture](docs/architecture/system-architecture.md): how the parts fit together
- [Roadmap](docs/roadmap.md): the 13 phases it was built in, all finished

<details>
<summary><b>For developers: run it without Docker for the app</b></summary>

You need Python 3.13, Node.js 22 or newer, Docker Desktop and Ollama. `bash infrastructure/scripts/check_env.sh` checks your computer. Create `.env` as described above, then start the database and the test mailbox:

```bash
docker compose up -d --wait
```

Start the API:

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

Start the website in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

| Address | What it is |
| --- | --- |
| http://localhost:5173 | The website |
| http://localhost:8000/api/docs | The API documentation |
| http://localhost:8025 | The test mailbox. Emails never leave your computer |

| To do this | Run this |
| --- | --- |
| Create the invented company | `python -m scripts.make_demo` in `backend` |
| Test the API | `python -m pytest` and `ruff check .` in `backend` |
| Test the website | `npm test`, `npm run lint` and `npm run build` in `frontend` |
| Click through the app in Chrome | `npm run test:browser` in `frontend` |
| Measure the answers again | `python -m evaluation.answers` in `backend` |
| Update documents after changing the search model | `python -m scripts.reindex` in `backend` |

</details>

## License

[MIT](LICENSE). Questions and suggestions are welcome: open an issue.
