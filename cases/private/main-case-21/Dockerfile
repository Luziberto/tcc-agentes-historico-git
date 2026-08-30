FROM python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707

COPY deps.pinned.txt /tmp/deps.pinned.txt
RUN pip install --no-cache-dir -r /tmp/deps.pinned.txt

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir --no-deps -e .

ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1

USER 65534:65534
