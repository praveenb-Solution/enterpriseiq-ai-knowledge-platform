# 12. Limit guessing, and record important actions

**Status:** accepted

**Choice:** five wrong passwords for one person from one internet address mean a wait of up to 15 minutes. There are wider limits for one address (30) and for one person from all addresses together (50). Reset emails, new accounts and questions are limited too. Tries are counted in PostgreSQL. The audit log records account, people and document actions. Each record about people or documents is saved in the same database transaction as the action. Admins can read it, and the API has no way to change or delete a record.

**Why:** a limit only for the person would let any stranger lock them out, and a limit only for the address would miss many computers guessing together. Counting in the database survives a restart and needs no extra program. Each try is counted before the password is checked, so many tries at the same moment do not slip through. Unknown emails are treated the same, so nobody learns who has an account.

**Cost:** more than five sign-ins for the same person in the same instant can be refused, even with the right password. A large attack from many addresses can still make one person wait. Behind a proxy, all visitors seem to share one address until the proxy is configured. Someone with direct access to the database can still change the log, and old records are never deleted. Admins see when their members sign in, even if the person works in another organization at that moment.
