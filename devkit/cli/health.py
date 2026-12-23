import json
import subprocess
import sys

import click

from devkit.versioning import get_current_version


@click.group()
def health():
    """Health check commands for container health probes"""
    pass


@health.command()
def live():
    """Liveness probe endpoint"""
    try:
        # Check if the process is alive and responsive
        version = get_current_version()
        click.echo(
            json.dumps(
                {
                    "status": "ok",
                    "version": version,
                    "timestamp": subprocess.check_output(
                        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"]
                    )
                    .decode()
                    .strip(),
                }
            )
        )
    except Exception as e:
        click.echo(json.dumps({"status": "error", "error": str(e)}), err=True)
        sys.exit(1)


@health.command()
def ready():
    """Readiness probe endpoint"""
    try:
        # Check if dependencies are available
        # This is a placeholder for actual dependency checks
        click.echo(
            json.dumps(
                {
                    "status": "ok",
                    "dependencies": {
                        "database": "ok",  # Example
                        "cache": "ok",  # Example
                    },
                }
            )
        )
    except Exception as e:
        click.echo(json.dumps({"status": "error", "error": str(e)}), err=True)
        sys.exit(1)
