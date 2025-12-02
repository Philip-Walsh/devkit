# Release Process Breakdown

This document details the exact steps required to build, secure, and publish artifacts. It compares the **Manual Process** (what you would do without DevKit) with the **DevKit Process** (how DevKit automates it).

## 1. Container Release (Docker)

### Manual Process (Without DevKit)

To achieve a secure, signed, and SBOM-included release manually, you would need to run the following sequence of commands. This requires `docker`, `trivy`, `syft`, and `cosign` to be installed and configured on the machine.

```bash
# 1. Build the image
docker build -t ghcr.io/user/repo:1.0.0 .

# 2. Scan for vulnerabilities (Fail on Critical)
trivy image --exit-code 1 --severity CRITICAL ghcr.io/user/repo:1.0.0

# 3. Generate SBOM (Software Bill of Materials)
syft ghcr.io/user/repo:1.0.0 -o spdx-json > sbom.spdx.json

# 4. Push the image
docker push ghcr.io/user/repo:1.0.0

# 5. Sign the image (and attach SBOM)
# Requires COSIGN_PASSWORD and private key
cosign sign --key cosign.key -a sbom=sbom.spdx.json ghcr.io/user/repo:1.0.0
```

### DevKit Process

DevKit bundles all these tools and steps into a single command. It runs inside a Docker container, so you don't need to install `trivy`, `syft`, or `cosign` on your host or CI runner.

```bash
# Run all the above steps in one go
devkit docker secure \
  --dockerfile Dockerfile \
  --image ghcr.io/user/repo:1.0.0 \
  --push
```

---

## 2. Python Package Release (PyPI)

### Manual Process (Without DevKit)

To publish a Python package, you need `poetry` installed and configured with credentials.

```bash
# 1. Configure credentials (if not already set)
poetry config pypi-token.pypi $PYPI_TOKEN

# 2. Build the package
poetry build

# 3. Publish
poetry publish
```

### DevKit Process

DevKit wraps Poetry to provide a consistent interface and handles credential loading from environment variables or `.env` files automatically.

```bash
# Publish using environment variables (PYPI_USERNAME/PASSWORD)
devkit pypi publish

# OR using an .env file
devkit pypi publish --env-file .env
```

## Summary of Benefits

| Feature | Manual Process | DevKit Process |
|---------|----------------|----------------|
| **Tooling** | Requires installing/updating `trivy`, `syft`, `cosign`, `poetry` manually. | "Batteries included" Docker image with all tools pre-installed and updated weekly. |
| **Complexity** | Multiple commands, pipes, and flag combinations to remember. | Single declarative commands (`docker secure`, `pypi publish`). |
| **Security** | Easy to skip steps (scanning, signing) if rushing. | Enforces security best practices (scanning, signing) by default. |
| **CI/CD** | Verbose workflow files with many steps. | Clean, readable workflow files using the DevKit container. |
