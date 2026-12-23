import click

from devkit.cli.health import health
from devkit.cli.pypi import pypi

from .docker import docker
from .env import format, setup, status
from .git import create, push
from .version import version


@click.group()
def cli():
    """DevKit CLI - Development workflow automation tool"""
    pass


# Add commands and groups
cli.add_command(create)
cli.add_command(push)
cli.add_command(format)
cli.add_command(setup)
cli.add_command(status)
cli.add_command(version)
cli.add_command(docker)
cli.add_command(health)
cli.add_command(pypi)

if __name__ == "__main__":
    cli()
