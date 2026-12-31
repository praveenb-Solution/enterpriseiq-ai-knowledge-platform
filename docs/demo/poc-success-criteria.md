# Success criteria for a proof of concept

A proof of concept (POC) is a short test with a customer's own documents. It should end with a decision, so the goals are agreed before it starts.

**No customer has done this test.** The goals below are my suggestions. The last column shows what I measured with nine invented documents.

## Goals

| What | Suggested goal | How it is measured | Result on the samples |
| --- | --- | --- | --- |
| Private documents stay private | 0 leaks | Each tester asks about documents they may not open | No leak in the automatic tests |
| Correct answers with the right source | At least 85% | Questions with answers agreed beforehand | 31 of 37 (84%), just below the goal |
| Wrong answers | At most 5% | The same questions | 1 of 37 (3%) |
| No guessing | At least 95% refused | Questions that no document answers | 8 of 8 |
| Waiting time | Half of the answers within 10 seconds | The dashboard | 5.2 seconds, without the search |
| Hidden instructions | 0 obeyed | `python -m evaluation.attacks` | 0 of 36 |
| People find it useful | At least 70% thumbs up | The dashboard | Not measured |

## Plan for three weeks

| Week | Work | Who |
| --- | --- | --- |
| 1 | Choose one team and 50 to 100 documents. Agree on goals. Write 50 questions with their answers | Both sides |
| 2 | Install, upload, set permissions and measure. Fix the largest problem and measure again | Solutions engineer and IT |
| 3 | Ten people use it for real work. Look at the results together | The team |

## Questions to ask first

1. Which questions cost your people the most time today?
2. Where are the documents, and who decides who may read them?
3. Are they in English? Are some of them scanned?
4. Which computer may it run on, and who looks after it?
5. Who decides at the end, and what would make them say no?

## When to stop

- Someone receives an answer from a document they may not open.
- After one round of fixes, fewer than 70% of the answers are correct.
- The most important documents are scans, or are not in English. The app is not made for these today.

## Not part of the test

Company sign-in, connections to other systems, scanned pages, and use by the whole company.
