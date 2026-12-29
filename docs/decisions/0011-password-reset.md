# 11. Reset passwords with a one-time link by email

**Status:** accepted

**Choice:** someone who forgot their password receives a link by email. It works once, for 30 minutes, and only its hash is stored. A new password signs the person out on every device and sends a second email that says so. During development, Mailpit catches every email on this computer. A real mail server can be set in `.env`.

**Why:** an admin never needs to know or choose someone's password. The page gives the same reply for every address, and the work is done after the reply, so nobody can learn from the text or the speed who has an account. The secret stands after the # in the link, a part that browsers never send to a server.

**Cost:** whoever can read a person's email can take over the account. An access token that was already given out keeps working for up to 15 minutes. One person can get one link per minute, and one internet address can ask 10 times in 15 minutes.
