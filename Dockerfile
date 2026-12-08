FROM python:3-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libltdl7 \
        libkrb5-3 \
        libgssapi-krb5-2 && \
    rm -rf /var/lib/apt/lists/*

EXPOSE 8000

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY requirements.txt .
# RUN python -m pip install --no-cache-dir -r ./requirements.txt
# RUN --mount=type=cache,target=/root/.cache/pip \
#     pip install -r ./requirements.txt
RUN --mount=type=cache,target=/root/.cache/uv \
    uv pip install --system -r ./requirements.txt

WORKDIR /app
COPY . /app

RUN adduser -u 5678 --disabled-password --gecos "" appuser && chown -R appuser /app
USER appuser

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
