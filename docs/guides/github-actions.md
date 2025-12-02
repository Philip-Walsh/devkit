# Using DevKit with GitHub Actions

DevKit is designed to be easily integrated into your GitHub Actions workflows.

## Installation in CI

You can install DevKit directly from GitHub or PyPI (once published).

```yaml
steps:
  - name: Set up Python
    uses: actions/setup-python@v4
    with:
      python-version: '3.10'

  - name: Install DevKit
    run: |
      pip install git+https://github.com/Philip-Walsh/devkit.git
```

## Common Workflows

### Secure Docker Build

This workflow builds a Docker image, scans it for vulnerabilities, signs it, and pushes it to a registry.

```yaml
name: Secure Build

on:
  push:
    branches: [ "main" ]

jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
      id-token: write # Required for Cosign keyless signing

    steps:
      - uses: actions/checkout@v3

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2

      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKERHUB_USERNAME }}
          password: ${{ secrets.DOCKERHUB_TOKEN }}

      - name: Install DevKit
        run: pip install git+https://github.com/Philip-Walsh/devkit.git

      - name: Build and Secure
        run: |
          devkit docker secure \
            --name my-app \
            --registry ${{ secrets.DOCKERHUB_USERNAME }}/my-app \
            --push
```

### Version Bump on Merge

Automatically bump the version when a PR is merged.

```yaml
name: Bump Version

on:
  push:
    branches: [ "main" ]

jobs:
  bump:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
        with:
          fetch-depth: 0

      - name: Install DevKit
        run: pip install git+https://github.com/Philip-Walsh/devkit.git

      - name: Bump Version
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          devkit version bump patch --push
```
