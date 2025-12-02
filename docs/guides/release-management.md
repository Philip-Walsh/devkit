# Release Management Guide

This guide covers the complete release process for DevKit, including versioning, Docker image building, and publishing to GitHub and Docker registries.

## Overview

DevKit uses a semantic versioning approach and automates much of the release process. The release workflow consists of:
1.  Bumping the version
2.  Building and testing the Docker image
3.  Pushing the image to a registry
4.  Creating a Git tag
5.  Creating a GitHub release

## Prerequisites

- Docker installed and running
- Access to a Docker registry (Docker Hub, GitHub Container Registry, or local)
- `syft`, `trivy`, `cosign` installed (optional, for full security features)

## Environment Variables

The following environment variables are used by DevKit for automation and authentication:

| Variable | Description | Required For |
|----------|-------------|--------------|
| `GITHUB_TOKEN` | GitHub Personal Access Token | Creating releases, pushing to GHCR |
| `DOCKER_USERNAME` | Docker Registry Username | Publishing to Docker Hub |
| `DOCKER_PASSWORD` | Docker Registry Password | Publishing to Docker Hub |
| `PYPI_USERNAME` | PyPI Username | Publishing to PyPI (if not using token) |
| `PYPI_PASSWORD` | PyPI Password/Token | Publishing to PyPI |
| `COSIGN_PASSWORD` | Password for Cosign private key | Signing images |

## Release Process

### 1. Bump Version

Increment the version based on the change type:

```bash
# Patch (bug fixes)
devkit version bump patch

# Minor (new features)
devkit version bump minor

# Major (breaking changes)
devkit version bump major
```

### 2. Build and Test

Build the Docker image and run tests:

```bash
# Build and test locally
devkit docker release --registry localhost:5000/devkit --test
```

### 3. Publish Docker Image

Push the image to your registry:

```bash
# Push to registry
devkit docker release --registry ghcr.io/your-username/devkit --push
```

### 4. Publish to PyPI

Publish the package to PyPI using environment variables or an env file:

```bash
# Using environment variables (PYPI_USERNAME/PYPI_PASSWORD)
devkit pypi publish

# Using an .env file
devkit pypi publish --env-file .env
```

### 5. Create Git Tag

Create and push a git tag for the release:

```bash
# Get current version
VERSION=$(devkit version current)

# Create tag
git tag -a v$VERSION -m "Release v$VERSION"
git push origin v$VERSION
```

### 5. GitHub Release

1.  Go to the [Releases page](https://github.com/Philip-Walsh/devkit/releases).
2.  Click "Draft a new release".
3.  Select the tag you just pushed.
4.  Generate release notes or paste from `CHANGELOG.md`.
5.  Click "Publish release".

## Automation

You can automate this process using the `release.sh` script (if available) or, preferably, using the GitHub Actions workflow defined in `.github/workflows/publish.yml`.

### GitHub Actions

The `Publish` workflow automatically:
-   Builds and publishes to TestPyPI on pushes to `dev`.
-   Builds and publishes to PyPI on GitHub Releases.

To trigger a production release:
1.  Draft a new release on GitHub.
2.  Publish it.
3.  The workflow will automatically build and publish the package to PyPI.
