# DevKit Documentation

Welcome to the DevKit documentation. DevKit simplifies secure container development by turning complex, multi-step security processes into simple commands.

## Guides

- [Dogfooding Guide](guides/dogfooding.md) - How to use DevKit to manage DevKit itself
- [Git Hooks Guide](guides/git-hooks.md) - Using DevKit's Git hooks functionality
- [Release Management Guide](guides/release-management.md) - Complete release process documentation
- [Project Compatibility Guide](guides/project-compatibility.md) - Using DevKit with different project structures
- [GitHub Actions Guide](guides/github-actions.md) - Integrating with CI/CD

## Reference

- [README.md](../README.md) - Project overview and quick start
- [ABOUT.md](reference/about.md) - Project philosophy and principles
- [SECURITY.md](reference/security.md) - Security features and best practices
- [ROADMAP.md](reference/roadmap.md) - Future development plans
- [CHANGELOG.md](reference/changelog.md) - Version history

## Getting Started

```bash
# Install DevKit
pip install git+https://github.com/Philip-Walsh/devkit.git

# Initialize DevKit in your project
cd your-project
devkit init

# Build and scan a secure container in one step
devkit docker secure --dockerfile=Dockerfile
``` 