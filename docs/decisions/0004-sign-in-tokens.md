# 4. Use short access tokens and rotating refresh tokens

**Status:** accepted

**Choice:** a JWT access token that lasts 15 minutes, and a refresh token that is replaced each time it is used. The refresh token is kept in a cookie that JavaScript cannot read.

**Why:** a stolen access token stops working quickly. If an old refresh token is used again, the session can be ended.

**Cost:** it is more complex than one long session, and refresh tokens must be stored in the database as hashes.
