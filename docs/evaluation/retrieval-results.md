# How well does the search find answers?

Model: `sentence-transformers/all-MiniLM-L6-v2`. 9 invented documents, 37 questions with a known answer and 8 without one.

Top 3 means: the passage with the answer was among the first three. MRR is 1.00 when it is always first. Created by `python -m evaluation.retrieval`.

| Setting | Passages | Top 1 | Top 3 | Top 5 | MRR | Score, answer exists (lowest / middle) | Score, no answer (middle / highest) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 800 characters | 16 | 29/37 (78%) | 33/37 (89%) | 35/37 (95%) | 0.85 | 0.17 / 0.36 | 0.25 / 0.37 |
| 800 characters, with title | 16 | 30/37 (81%) | 34/37 (92%) | 35/37 (95%) | 0.87 | 0.20 / 0.38 | 0.25 / 0.41 |
| 400 characters | 25 | 25/37 (68%) | 33/37 (89%) | 34/37 (92%) | 0.80 | 0.17 / 0.38 | 0.26 / 0.31 |
| 400 characters, with title | 25 | 28/37 (76%) | 34/37 (92%) | 34/37 (92%) | 0.84 | 0.20 / 0.38 | 0.27 / 0.35 |
| 200 characters | 46 | 26/37 (70%) | 33/37 (89%) | 34/37 (92%) | 0.80 | 0.26 / 0.48 | 0.27 / 0.35 |
| 200 characters, with title | 46 | 27/37 (73%) | 34/37 (92%) | 34/37 (92%) | 0.83 | 0.20 / 0.44 | 0.27 / 0.42 |

Answers that were not in the top 3:

- 800 characters: How much holiday do I get? (place 4); When do I need a medical certificate? (place 11); What can I spend on accommodation in Manhattan? (place 4); Can a deleted file be recovered after two months? (place 6)
- 800 characters, with title: When do I need a medical certificate? (place 9); What can I spend on accommodation in Manhattan? (place 4); Can a deleted file be recovered after two months? (place 6)
- 400 characters: When do I need a medical certificate? (place 13); What can I spend on accommodation in Manhattan? (place 4); Can a deleted file be recovered after two months? (place 7); May guests take pictures? (place 7)
- 400 characters, with title: When do I need a medical certificate? (place 13); Can a deleted file be recovered after two months? (place 7); May guests take pictures? (place 7)
- 200 characters: How much holiday do I get? (place 6); When do I need a medical certificate? (place 16); Can a deleted file be recovered after two months? (place 9); How long is the trial period for new staff? (place 4)
- 200 characters, with title: How much holiday do I get? (place 6); When do I need a medical certificate? (place 15); Can a deleted file be recovered after two months? (place 10)

This is a small test on short, invented documents. It helps to compare settings, but real documents may give different results.
