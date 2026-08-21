# Canonical Dockerfile for real-case-03 (WebOb packaging).
# Python 3.8: suite uses Thread.isAlive (removed in 3.9+); same controlled bookworm family as Bleach.
FROM python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f
WORKDIR /opt/project
COPY . /opt/project
RUN python -m pip install --no-cache-dir -U 'pip==24.2' 'setuptools==75.1.0' 'wheel==0.44.0' \
    && python -m pip install --no-cache-dir \
        'pytest==8.3.3' \
        '.' \
    && chown -R 65534:65534 /opt/project
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
USER 65534:65534
