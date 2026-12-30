# 13. Count dashboard numbers from saved rows, and show only totals

**Status:** accepted

**Choice:** the dashboard counts questions, replies, ratings and documents with database queries each time it is opened. Nothing is estimated and no separate statistics are stored. Admins see totals, never the text of a question. Days follow the time zone of the person who looks.

**Why:** numbers that come straight from the saved rows cannot drift away from them. The typical time is the median, because one very slow answer would pull an average up. Without questions, the page shows a dash instead of 0%, because there is nothing to measure.

**Cost:** deleted conversations disappear from the totals too, so a number for an old day can go down. In a very small organization, an admin may guess who asked. Counting on every visit gets slower with very many questions. "Answered" means the AI gave an answer with sources, not that the answer was right.
