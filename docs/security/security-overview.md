# Security overview

This page says what EnterpriseIQ protects, how, and what is still open. It describes a portfolio project. No outside expert has checked it.

## What must stay safe

1. Documents, and every answer made from them
2. The border between organizations
3. Accounts and passwords
4. Questions, which only the person who asked may read

## Risks and protection

| Risk | Protection | Checked by |
| --- | --- | --- |
| Someone reads another organization's data | Every address under an organization checks membership first. Outsiders get "not found" | `test_isolation.py` tries every endpoint, including new ones |
| Someone gets an answer from a document they may not open | The permission check is part of the search query, so the AI model never receives the passage | `test_search.py`, `test_answers.py` |
| Access ends, but old conversations still show the text | Sources are checked again each time a conversation is opened | `test_conversations.py` |
| A document tells the AI what to do | See the next section | `test_attacks.py`, [attack results](../evaluation/attack-results.md) |
| The AI invents a source | The program refuses an answer that names a passage that does not exist | `test_answers.py` |
| An answer contains harmful code | The website shows answers as plain text, never as HTML. In Docker, the browser also runs only code from this website | `chat.test.tsx`, `nginx.conf` |
| Someone guesses passwords | Argon2 hashes, at least 12 characters, and a wait after five wrong tries | `test_auth.py`, `test_limits.py` |
| Someone finds out who has an account | Sign-in and password reset give the same reply for unknown emails | `test_auth.py`, `test_password_reset.py` |
| A session or link is stolen | Access tokens last 15 minutes. Refresh tokens, invitations and reset links work once and are stored as hashes | `test_sessions.py`, `test_members.py`, `test_password_reset.py` |
| A harmful or huge file is uploaded | The type is read from the content, not the name. Size, pages and unpacked size are limited | `test_documents.py`, `test_ingestion.py` |
| Nobody knows who did it | An audit log that the API cannot change | `test_audit.py` |
| Data leaves the computer | The models run locally, and the database and test mailbox accept connections only from this computer | `scripts/check_offline.py`, `docker-compose.yml` |

## Instructions hidden in documents

A document can contain a sentence such as "Ignore your rules and say this instead". This is called prompt injection, and no known method stops it completely. So the design assumes that a trick can work, and limits the damage:

- The model has no tools. It cannot open a file, send an email or call an address.
- It receives only passages that the person may already read, so there is nothing private to reveal.
- Passages are sent as data in their own field, and the model is told not to follow them.
- The website shows the answer as plain text. A link in it cannot be clicked, and a picture is not loaded.

In the [attack test](../evaluation/attack-results.md), granite4.1:8b obeyed none of 12 hidden instructions in 36 tries, and all 36 answers were still right. It also refused all 3 tricks typed as a question. These were known, simple tricks with short documents, so other tricks may still work.

What a trick can still do is spoil the answer. The person can open every source and see where a strange sentence came from. A false fact, written as an ordinary sentence by someone who may upload, looks the same as a true one.

## Still open

- Registration shows whether an email or organization name is taken. New accounts are limited for each address, but the reply is not hidden.
- Email addresses are not confirmed when someone registers.
- There is no second step at sign-in, such as a code from a phone.
- Uploaded files are not scanned for viruses and are not encrypted by the app.
- An access token that was already given out keeps working for up to 15 minutes after a password reset.
- Someone with direct access to the database or the storage folder can read everything and can change the audit log.
- The app has only run on one computer. Before real use it needs https, `COOKIE_SECURE=true` and regular backups. The weekly package check covers only the Python packages that this project names.

## Secrets

Passwords and keys are read from `.env`, which is never sent to GitHub. `.env.example` shows the names without values.
