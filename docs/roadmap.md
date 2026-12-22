# Roadmap

A phase is finished when its tests pass, the app still runs, the README is updated and the commit is on GitHub.

| Phase | Result | Finished when |
| --- | --- | --- |
| 0 | Repository and tool check | The check script finds every required tool |
| 1 | Architecture, API and website skeleton | Both start, and the health check answers |
| 2 | Database and migrations | Migrations run forward and back on an empty database |
| 3 | Registration, sign-in, roles | Wrong passwords and expired tokens are refused |
| 4 | Organizations and members | One organization cannot reach another's data in any test |
| 5 | Document upload and processing | PDF, DOCX and TXT work, and broken files give a clear error |
| 6 | Embeddings and vector search | Retrieval is measured on a small test set |
| 7 | Answers from a local model | Answers cite real sources, or say there is not enough information |
| 8 | Chat interface | A person can ask, read sources and return to a conversation |
| 9 | Security review and audit log | Prompt-injection and access tests pass |
| 10 | Dashboard | Every number comes from the database |
| 11 | Full test suite and CI | GitHub runs all tests on every push |
| 12 | Docker | A clean copy starts with one command |
| 13 | Demo and case study | The demo runs from start to finish |
