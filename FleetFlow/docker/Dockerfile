# ---- Stage 1: dependencies build ----
FROM python:3.12-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt


# ---- Stage 2: runtime ----
FROM python:3.12-slim

WORKDIR /app

RUN groupadd -r app && useradd -r -g app app

COPY --from=builder /root/.local /home/app/.local
ENV PATH="/home/app/.local/bin:$PATH"
ENV PYTHONUNBUFFERED=1

COPY --chown=app:app . .

USER app

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "run:app"]
