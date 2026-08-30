# Canonical Dockerfile for main-case-01 (urllib3 1.26.3 packaging).
FROM python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f
WORKDIR /opt/project
COPY . /opt/project
RUN python -m pip install --no-cache-dir -U 'pip==24.2' 'setuptools==75.1.0' 'wheel==0.44.0' \
    && python -m pip install --no-cache-dir \
        'six==1.16.0' \
        'mock==3.0.5' \
        'pytest==4.6.9' \
        '.' \
    && chown -R 65534:65534 /opt/project
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
USER 65534:65534
