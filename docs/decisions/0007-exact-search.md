# 7. Compare the question with every allowed passage

**Status:** accepted

**Choice:** the search compares the question with every passage the person may read, without a vector index.

**Why:** the results are exact. An approximate index such as HNSW is faster, but it picks its candidates before the permission rule is applied, so a person with few documents could get too few results.

**Cost:** search time grows with the number of passages. The limit of 500 documents for each organization keeps it small. If it becomes slow, an index can be added and measured.
