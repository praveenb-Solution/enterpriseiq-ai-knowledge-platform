# 14. Run every test on GitHub, with stand-ins for the AI models

**Status:** accepted

**Choice:** GitHub runs all tests after each push: the API tests with a real PostgreSQL, the website tests, and five browser tests that click through the app in Google Chrome. The browser tests use the real API and database, but small stand-ins for the two AI models and for email.

**Why:** a mistake shows up minutes after a push, on a clean computer that has none of my local files. The stand-ins make each run fast, free and the same every time. The browser tests cover what no other test can: that the website, API and database work together.

**Cost:** a green check says nothing about the quality of the answers. That is measured with the real models on my computer, by `evaluation.answers`, `evaluation.retrieval` and `evaluation.attacks`. The tests run only in Chrome, not in Safari or Firefox. The package check covers the Python packages this project names, not the ones they bring along.

**What went wrong first:** on a fast computer, two browser tests typed into the old page just before the new one appeared. Now every step waits for the new page. Failed tests are not repeated automatically, because that would have hidden this mistake.
