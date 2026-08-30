FROM python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f

COPY deps.pinned.txt /tmp/deps.pinned.txt
RUN pip install --no-cache-dir -r /tmp/deps.pinned.txt

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir --no-deps -e .

ENV PYTHONPATH=/app/src
ENV PYTHONDONTWRITEBYTECODE=1

USER 65534:65534
