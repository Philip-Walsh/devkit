# DevKit

DevKit simplifies secure container development by turning complex, multi-step security processes into simple commands. It's like having a DevOps expert built into your CLI.

## Quick Start

### Installation

```bash
# Install with pip (not yet published to PyPI)
pip install git+https://github.com/Philip-Walsh/devkit.git

# Or with Poetry
poetry add git+https://github.com/Philip-Walsh/devkit.git
```

### Basic Usage

```bash
# Build and secure a container
devkit docker secure

# Create a new feature branch
devkit create feature my-feature

# Push changes with checks
devkit push
```

## Features

- **Docker Security**: Build, scan, sign, and generate SBOMs in one go.
- **Git Workflow**: Enforce branch naming and run pre-push checks.
- **Environment**: Setup and verify development environments.
- **Versioning**: Semantic versioning management.

## Commands

- `devkit docker`: Manage Docker images (build, scan, sign, sbom, secure).
- `devkit git`: Manage git branches and pushes (create, push).
- `devkit env`: Manage development environment (setup, status, format).
- `devkit version`: Manage project versioning.
- `devkit health`: Check container health.

## Documentation

- [GitHub Actions Guide](docs/guides/github-actions.md)
- [Security Features](docs/reference/security.md)
- [CI/CD Principles](docs/reference/about.md)
- [Roadmap](docs/reference/roadmap.md)
- [Changelog](docs/reference/changelog.md)

## License

MIT. See [LICENSE](LICENSE).
