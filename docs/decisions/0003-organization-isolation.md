# 3. Separate organizations by a column, checked in every query

**Status:** accepted

**Choice:** all organizations share the same tables. Each row that belongs to an organization stores its `organization_id`.

**Why:** it is simpler to run than one database per customer. Permission checks happen inside the search, so the AI never receives a passage the person may not read.

**Cost:** one forgotten filter could expose data. Shared query functions and tests that try to cross organizations reduce this risk.
