# Case study: answers from documents, without leaking them

This is a personal portfolio project. It has no customers, and all companies and documents in it are invented. The numbers were measured on one MacBook Air.

## The problem

Employees search policies, PDFs and shared folders for simple answers. A general AI tool is faster, but brings two risks: it can guess, and it can show text to someone who should not see it.

The aim was an assistant that answers only from the organization's documents, respects who may read each one, shows its sources, and costs nothing for AI services.

## The solution

A React website talks to one FastAPI program. PostgreSQL stores people, permissions, passages and their vectors. Two AI models run on the same computer: a small one for searching, and granite4.1:8b in Ollama for writing. See [how an answer is made](../architecture/rag-pipeline.md).

## The decisions that mattered

| Decision | Why | What it costs |
| --- | --- | --- |
| Check permissions inside the search query | Forbidden text is never loaded, so the AI cannot repeat it | The search compares every allowed passage, which gets slower with many documents |
| Keep vectors in PostgreSQL | One database holds text and permissions, so one query can use both | A special vector database may be faster at a large size |
| Let the program check the sources | An invented source is never shown | Some good answers may be refused |
| Run the AI locally | No document leaves the computer, and there is no bill | Slower and less able than large paid models |
| Build without an AI framework | Each step is short and can be tested alone | More code of my own |

All 15 are in [docs/decisions](../decisions).

## Results

| Test | Result |
| --- | --- |
| The right passage is in the top three | 34 of 37 |
| The answer is correct, with the right source | 31 of 37 |
| Questions without an answer are refused | 8 of 8 |
| Hidden instructions that the AI obeyed | 0 of 36 |
| Typical time to write an answer | 5.2 seconds |

These are small tests with short documents. They help to compare settings, but they do not predict results with real ones.

## What did not go as expected

- **Smaller passages were not better.** I expected 400 characters to beat 800. In the test they did not, so 800 stayed.
- **The search score cannot tell whether an answer exists.** Some questions without an answer scored higher than questions with one. A fixed limit would have failed, so the model decides from the text.
- **The faster model was not good enough.** The 3b model needed half the time, but four of its answers named the wrong source.
- **The search library went online.** It contacted huggingface.co while loading, although the model was already on the computer. Now it is told to stay offline, and a script checks it.
- **Browser tests failed on a faster computer.** They typed before the next page was there. Now each step waits for the new page.

## What is missing

Company sign-in, a second step at sign-in, scanned pages, virus scanning, connections to other systems, and a test with many people at once. The [security overview](../security/security-overview.md) lists the open risks.

## What I would do next with a customer

Not more features. I would run a [three-week test](../demo/poc-success-criteria.md) with one team and their own documents, then fix what the numbers show. My first guess is the search: five questions were refused without need, and in two of them the search had missed the passage. A search that combines meaning with exact words may help.
