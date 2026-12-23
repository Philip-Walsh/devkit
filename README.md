# DevKit

DevKit simplifies secure container development by turning complex, multi-step security processes into simple commands. It's like having a DevOps expert built into your CLI.

Requires Python 3.11 or newer.

## Installation

DevKit is not published on PyPI (the `devkit` name there belongs to an unrelated project), so install it from the repository.

```bash
# pipx
pipx install git+https://github.com/Philip-Walsh/devkit.git

# uv
uv tool install git+https://github.com/Philip-Walsh/devkit.git

# pip
pip install git+https://github.com/Philip-Walsh/devkit.git
```

## Usage

```text
$ devkit --help
Usage: devkit [OPTIONS] COMMAND [ARGS]...

  DevKit CLI - Development workflow automation tool

Commands:
  create   Create a new branch with proper naming convention
  docker   Docker image management
  format   Format all code files
  health   Health check commands for container health probes
  push     Push changes with pre-push checks
  pypi     PyPI package management commands.
  setup    Setup development environment
  status   Check development environment status
  version  Version management commands
```

### Git workflow

```bash
# Create a branch; BRANCH_TYPE is one of feature, bugfix, release, hotfix
devkit create feature my-feature

# Run pre-push checks, then push (target branch defaults to dev; main is refused)
devkit push
```

### Docker

```bash
# Build an image from ./Dockerfile
devkit docker build --name my-app

# Build, scan, generate an SBOM, sign and optionally push in one run
devkit docker secure --registry ghcr.io/me/my-app --signing-key cosign.key --push

# Individual steps
devkit docker scan my-app:latest
devkit docker sbom my-app:latest --output-file sbom.json
devkit docker sign my-app:latest --key cosign.key
devkit docker verify my-app:latest --key cosign.pub
devkit docker tag my-app:latest ghcr.io/me/my-app --push
```

The `docker` group needs the Docker CLI on `PATH`; `scan`, `sbom` and `sign` additionally need Trivy, Syft and Cosign.

### Versioning

```bash
devkit version current
devkit version bump patch            # commits and tags by default
devkit version bump minor --no-tag
devkit version set 2.0.0
```

### Environment, health and PyPI

```bash
devkit setup        # create the development environment
devkit status       # report on it
devkit format       # black, plus npm run format:all when package.json exists

devkit health live  # liveness probe for container runtimes
devkit health ready # readiness probe

devkit pypi build
devkit pypi publish # credentials come from environment variables, see --help
```

Run `devkit <command> --help` for every option.

## Development

Poetry manages the project. Any Poetry 2.x works; `uvx poetry` runs it without a global install.

```bash
git clone https://github.com/Philip-Walsh/devkit.git
cd devkit
poetry install

poetry run pytest
poetry run ruff check .
poetry run black --check .
poetry run isort --check .
```

## Documentation

- [GitHub Actions Guide](docs/guides/github-actions.md)
- [Security Features](docs/reference/security.md)
- [CI/CD Principles](docs/reference/about.md)
- [Roadmap](docs/reference/roadmap.md)
- [Changelog](docs/reference/changelog.md)

## License

MIT. See [LICENSE](LICENSE).
