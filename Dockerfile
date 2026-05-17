FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates whois \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
COPY aegis ./aegis
RUN pip install . && playwright install --with-deps chromium

VOLUME ["/app/artifacts"]
ENTRYPOINT ["aegis"]
CMD ["--help"]
