# 15. Run the app in Docker, and the AI model outside it

**Status:** accepted

**Choice:** one command starts the website, API, database and test mailbox in Docker. nginx sends the finished website and passes `/api` on. Ollama stays outside. Daily development still works without the two app containers.

**Why:** people can try the project without installing Python or Node. Docker on a Mac cannot use the graphics chip, so the AI model would be much slower inside it. With one address for website and API, the sign-in cookie needs no exceptions for other addresses.

**Protection:** only the website, the database and the mailbox have a port, and only for this computer. The website and the API run without administrator rights, their files cannot be changed, and secrets are never copied into an image. The browser is told to run only code from this website.

**Cost:** the API image is large, because of the search model's library. Only one API container can run at a time, because documents are processed inside it. On a Mac, Docker shows every visitor from the same address, so the limits for each address count all of them together.
