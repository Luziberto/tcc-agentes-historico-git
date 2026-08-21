# Canonical Dockerfile for real-case-01 (PyJWT packaging).
# Base tag is pinned by immutable digest (not a floating tag alone).
FROM python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707
WORKDIR /opt/project
COPY . /opt/project
# Pinned for reproducible audit/experimental builds (compatible with PyJWT 2.3/2.4).
RUN python -m pip install --no-cache-dir -U 'pip==24.2' 'setuptools==75.1.0' 'wheel==0.44.0' \
    && python -m pip install --no-cache-dir \
        'cryptography==41.0.7' \
        'pytest==8.3.3' \
        '.' \
    && chown -R 65534:65534 /opt/project
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
USER 65534:65534
