import click
import subprocess
import sys
from typing import List, Optional, Tuple

def run_command(
    command: List[str], capture_output: bool = True, check: bool = True
) -> Tuple[bool, Optional[str]]:
    """Run a shell command and return success status and output."""
    try:
        if capture_output:
            result = subprocess.run(
                command, check=check, capture_output=True, text=True
            )
            return True, result.stdout
        else:
            subprocess.run(command, check=check)
            return True, None
    except subprocess.CalledProcessError as e:
        if capture_output:
            click.echo(f"Error: {e.stderr}", err=True)
        return False, None
