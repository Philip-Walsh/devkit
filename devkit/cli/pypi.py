import os

import click
from dotenv import load_dotenv

from devkit.cli.utils import run_command


@click.group()
def pypi():
    """PyPI package management commands."""
    pass


@pypi.command()
@click.option(
    "--repository",
    "-r",
    default="pypi",
    help="Repository to publish to (default: pypi)",
)
@click.option(
    "--env-file",
    "-e",
    type=click.Path(exists=True),
    help="Path to .env file to load credentials from",
)
@click.option("--dry-run", is_flag=True, help="Perform a dry run")
def publish(repository, env_file, dry_run):
    """Publish the package to PyPI.

    Credentials (username/password/token) are read from environment variables:
    - PYPI_USERNAME / PYPI_PASSWORD (for standard PyPI)
    - POETRY_HTTP_BASIC_<REPO>_USERNAME / POETRY_HTTP_BASIC_<REPO>_PASSWORD
      (for custom repos)
    - POETRY_PYPI_TOKEN_<REPO> (for tokens)

    You can provide an .env file using --env-file.
    """
    if env_file:
        click.echo(f"Loading environment from {env_file}...")
        load_dotenv(env_file)

    click.echo(f"Publishing to {repository}...")

    # Check for standard PYPI_USERNAME/PASSWORD and configure poetry if present
    # This is a convenience helper for CI/CD that sets these standard vars
    username = os.getenv("PYPI_USERNAME")
    password = os.getenv("PYPI_PASSWORD")

    if username and password:
        # If repository is pypi, we configure pypi-token if username is __token__
        if username == "__token__":
            run_command(f"poetry config pypi-token.{repository} {password}")
        else:
            run_command(f"poetry config http-basic.{repository} {username} {password}")

    cmd = f"poetry publish -r {repository}"
    if dry_run:
        cmd += " --dry-run"

    run_command(cmd)


@pypi.command()
def build():
    """Build the package."""
    click.echo("Building package...")
    run_command("poetry build")
