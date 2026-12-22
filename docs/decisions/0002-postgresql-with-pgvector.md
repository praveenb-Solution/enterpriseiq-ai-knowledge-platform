# 2. Store vectors in PostgreSQL

**Status:** accepted

**Choice:** PostgreSQL with pgvector, instead of a separate vector database.

**Why:** one query can search passages and check permissions together. There is one database to run, back up and secure.

**Cost:** a dedicated vector database may be faster with many millions of passages. This project will not reach that size.
