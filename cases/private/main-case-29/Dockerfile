FROM python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c

RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev libxml2-dev libxslt1-dev zlib1g-dev && rm -rf /var/lib/apt/lists/*

COPY deps.pinned.txt /tmp/deps.pinned.txt
RUN pip install --no-cache-dir -r /tmp/deps.pinned.txt

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir --no-build-isolation --no-deps -e .

ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1

USER 65534:65534
