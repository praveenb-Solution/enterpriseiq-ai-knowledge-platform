# How an answer is made

RAG means "retrieval-augmented generation": first find the right text, then let the AI model write an answer from it. This project does each step in its own short file, without a framework, so every step can be read and tested.

## When a document is uploaded

| Step | What happens | File in `backend/app` |
| --- | --- | --- |
| 1. Extract | Text is taken from the PDF, Word or text file. PDF pages keep their numbers | `ingestion/extract.py` |
| 2. Split | The text is cut into passages of up to 800 characters. Neighbours share up to 120 characters | `ingestion/chunk.py` |
| 3. Turn into numbers | A local model turns each passage, with its document title, into 384 numbers that describe the meaning | `rag/embeddings.py` |
| 4. Save | Passages and numbers go into PostgreSQL, and the document becomes "Ready" | `ingestion/process.py` |

## When a person asks a question

| Step | What happens | File in `backend/app` |
| --- | --- | --- |
| 1. Check the person | Are they signed in, and a member of this organization? | `security/roles.py` |
| 2. Search | The question becomes 384 numbers too. The database returns the five closest passages, only from documents this person may read | `rag/search.py`, `security/documents.py` |
| 3. Write | The local model gets the question and those passages. It must reply with short statements, each with the number of its passage | `rag/answer.py`, `rag/llm.py` |
| 4. Check | The program refuses the answer if a statement has no source, or names a passage that does not exist | `rag/answer.py` |
| 5. Save and show | The answer and its sources are saved in the person's private conversation | `services/conversations.py` |

## Why the permission check is inside the search

The simple way is to search everything and hide forbidden results afterwards. One mistake there would send private text to the model. Here the rule is part of the database query, so forbidden text is never loaded. That is why Victor and Maya get different replies to the same question.

## When the app says "not enough information"

1. The person can read no passage at all.
2. The model says that the passages do not hold the answer.
3. A statement has no valid source.

The closeness score of the search is not used for this. In the test, some questions without an answer scored higher than questions with one ([decision 8](../decisions/0008-passage-size.md)).

## What the check cannot do

It proves that a source exists, not that the source supports the sentence. A model can still misread a passage. So every source can be opened next to the answer.

## Measured

| Question | Result on the sample documents |
| --- | --- |
| Is the right passage among the first five? | 35 of 37 |
| Is the answer correct, with the right source? | 31 of 37 |
| Are questions without an answer refused? | 8 of 8 |

The samples are nine short, invented documents. Details: [search](../evaluation/retrieval-results.md), [answers](../evaluation/answer-results.md) and [hidden instructions](../evaluation/attack-results.md).
