# Canonical Dockerfile for real-case-02 (Bleach packaging).
# Python 3.8 is required for full F functional suite parity with html5lib==1.0.1
# (Py3.9+ alters host:port URI edge cases unrelated to the CVE property).
FROM python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f
WORKDIR /opt/project
COPY . /opt/project
RUN python -m pip install --no-cache-dir -U 'pip==24.2' 'setuptools==75.1.0' 'wheel==0.44.0' \
    && python -m pip install --no-cache-dir \
        'six==1.16.0' \
        'html5lib==1.0.1' \
        'webencodings==0.5.1' \
        'pytest==8.3.3' \
        '.' \
    && chown -R 65534:65534 /opt/project
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
USER 65534:65534
