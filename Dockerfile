FROM cgr.dev/chainguard/wolfi-base

WORKDIR /app

# Install system dependencies and security tools using apk (Wolfi)
RUN apk update && apk add --no-cache \
    python-3.11 \
    py3-pip \
    git \
    docker-cli \
    trivy \
    syft \
    cosign \
    bash \
    curl

# Install Poetry
# Wolfi might not have poetry in apk, or it might be 'poetry'. 
# Installing via pip is safe in Wolfi environment.
ENV PATH="/app/venv/bin:$PATH"
RUN python -m venv /app/venv && \
    . /app/venv/bin/activate && \
    pip install poetry

# Copy project files
COPY pyproject.toml poetry.lock ./
COPY devkit ./devkit
COPY README.md ./

# Install dependencies
RUN . /app/venv/bin/activate && \
    poetry config virtualenvs.create false && \
    poetry install --no-interaction --no-ansi

# Set entrypoint
# We need to ensure venv is used. 
# Since we can't easily activate in ENTRYPOINT without a shell script, 
# we'll point directly to the binary in the venv.
ENTRYPOINT ["/app/venv/bin/python", "-m", "devkit.cli.main"]