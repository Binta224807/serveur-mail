# Backend Django — image de développement local
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc libpq-dev curl \
 && rm -rf /var/lib/apt/lists/*

COPY requirements/local.txt requirements/base.txt /tmp/req/
RUN pip install --no-cache-dir -r /tmp/req/local.txt

COPY . /app

EXPOSE 8000
