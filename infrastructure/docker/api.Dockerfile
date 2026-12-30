FROM python:3.13-slim

# The same folders as in the project, so the program finds storage and models_cache.
WORKDIR /project/backend
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HOME=/tmp/huggingface

# First only the list of packages: they are installed again only when this list changes.
COPY backend/requirements.txt .
# The extra address has the small PyTorch without support for graphics cards.
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt

COPY backend .
COPY sample_documents /project/sample_documents

# The program runs as a normal user, not as the administrator of the container.
RUN useradd --uid 1000 --no-create-home enterpriseiq \
    && mkdir -p /project/storage /project/models_cache \
    && chown enterpriseiq /project/storage /project/models_cache
USER enterpriseiq

EXPOSE 8000
# Only the website container can reach this port, so the address it passes on can be trusted.
CMD ["sh", "-c", "python -m alembic upgrade head && exec python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips '*'"]
