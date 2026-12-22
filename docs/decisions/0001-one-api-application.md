# 1. Build one API application, not microservices

**Status:** accepted

**Choice:** one FastAPI application, divided into clear modules, with a separate React website.

**Why:** one person can build, test and run it. A permission rule lives in one place instead of being repeated across services.

**Cost:** all parts are released and scaled together. If document processing slows down answers, it can move to a separate worker.
