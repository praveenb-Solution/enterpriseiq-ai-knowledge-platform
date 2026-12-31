# Demo script

About 12 minutes, for a mixed audience: a manager, an IT lead and a future user. The company in it, Bluebird Supply, is invented.

## Before the demo

1. Start the app with `docker compose --profile app up -d --wait`, and open Ollama.
2. Open http://localhost:8080 in a normal window and sign in as **Helen** (`helen@bluebird.example`), the admin.
3. Open a private window and sign in as **Victor** (`victor@bluebird.example`), who works in the warehouse. Two windows are needed because one browser window can hold only one person.
4. The password is in `storage/demo-login.json`. Never show this file on a shared screen.
5. Ask one question as Victor, then start a new conversation. The first answer is slow, because the AI model has to load.
6. As Helen, open `director-salaries.txt` and check that Victor is not chosen under **Sharing**.

## 1. The problem (1 minute)

> "People lose time searching policies and shared folders. A general AI tool can guess, or show a document to the wrong person. I'll show an assistant that answers only from your documents, and only from those that each person may open."

Ask: *"How do your people find an answer like this today?"*

## 2. An answer you can check (2 minutes)

As **Victor**, open **Ask** and type `What should I do if my computer is stolen?`

- Show the answer, then click the number behind it to open the passage.

> "The program checks that every source exists. If the AI names one that doesn't, the answer is refused."

## 3. The same question, different permissions (4 minutes)

1. As **Victor**, ask `What does the operations director earn?` The app says there is not enough information.
2. As **Helen**, open **Documents**, then `director-salaries.txt`. Choose **Victor Ruiz** and click **Save sharing**.
3. As **Victor**, ask the same question again. Now he gets the answer and its source.
4. As **Helen**, remove Victor and save.
5. As **Victor**, reload the page. The source of the old answer is gone. Ask again, and the app refuses again.

> "The permission is part of the search. When Victor isn't allowed, the AI never receives the file."

Say this too: the words of the old answer stay in his conversation. Only the source disappears.

## 4. It says when it does not know (1 minute)

As **Victor**, ask `What is the dress code?` No document answers this, so the app refuses instead of guessing.

## 5. What an admin sees (2 minutes)

As **Helen**, open **Dashboard**, then **Activity**.

> "Every number is counted from the database. Admins see how many questions were asked, but never the text of a question. Activity shows who shared what, and when."

## 6. Limits and next step (2 minutes)

> "Everything runs on this laptop, and no document leaves it. In my test with invented documents, 31 of 37 answers were correct, and all 8 questions without an answer were refused. Your documents will give other numbers, so the next step is a small test with them."

Then open the [success criteria](poc-success-criteria.md).

## Questions people ask

| Question | Short answer |
| --- | --- |
| Can it be wrong? | Yes. One of 37 answers in the test was marked wrong and five were refused without need. That is why each source can be opened |
| Does our data go to an AI company? | No. The models run on your own computer |
| Can we use our company sign-in (SSO)? | Not yet. It would have to be built |
| Can it read SharePoint or scanned pages? | Not yet. Today: PDF, Word and text files that are uploaded |
| How many people can use it at once? | Not measured. One AI model on one computer answers slowly when many people ask together |
| Can a document trick the AI? | In the test, 0 of 36 hidden tricks worked. New tricks may, so the AI has no tools and sees only what the person may read |

## If something goes wrong

- **No answer from the AI:** open Ollama, wait and ask again. Meanwhile, show the pictures in the [README](../../README.md).
- **A strange answer:** open the source and compare. Say what is wrong. It shows why sources matter.
- **Something else:** see [troubleshooting](../operations/troubleshooting.md).
