# PP-07 hardened CardHub image.
# Build stage: Debian 12 Python 3.11, the same Python as the distroless runtime, so installed wheels match.
# Pin both images by digest in your copy (step 2 shows how); Renovate then proposes digest updates.
FROM python:3.11-slim-bookworm AS build
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /src
COPY requirements.txt .
RUN pip install --target /deps -r requirements.txt
COPY app/ ./app/

# Runtime stage: distroless, no shell, no package manager, runs as user 65532 (nonroot).
FROM gcr.io/distroless/python3-debian12:nonroot
WORKDIR /app
COPY --from=build /deps /deps
COPY --from=build /src/app ./app
ENV PYTHONPATH=/deps PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 65532:65532
EXPOSE 8080
# Exec form: distroless has no shell or curl, so Python itself checks the health endpoint.
HEALTHCHECK --interval=30s --timeout=3s CMD ["python3", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)"]
ENTRYPOINT ["python3", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
