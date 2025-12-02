import click
import sys
import subprocess
from pathlib import Path
from .utils import run_command
from devkit.versioning import get_current_version

@click.command()
def format():
    """Format all code files"""
    commands = [
        # Python formatting
        ["black", "."],
        ["isort", "."],
        ["ruff", "check", ".", "--fix"],
        # JS/TS formatting if npm exists
        ["npm", "run", "format:all"]
    ]

    for cmd in commands:
        click.echo(f"Running: {' '.join(cmd)}")
        success, _ = run_command(cmd, capture_output=False)
        if not success:
            click.echo(f"❌ Formatting failed: {' '.join(cmd)}")
            sys.exit(1)

    click.echo("✅ All code formatting completed!")

@click.command()
def setup():
    """Setup development environment"""
    # Create virtual environment
    click.echo("Creating Python virtual environment...")
    success, _ = run_command(["python", "-m", "venv", ".venv"])
    if not success:
        click.echo("❌ Failed to create virtual environment")
        sys.exit(1)

    # Install Python dependencies
    click.echo("Installing Python dependencies...")
    # Use poetry if available, else pip
    if Path("poetry.lock").exists() or Path("pyproject.toml").exists():
         click.echo("Installing with Poetry...")
         success, _ = run_command(["poetry", "install"])
    else:
        pip_cmd = [".venv/bin/pip", "install", "-e", ".", "-r", "requirements.txt"]
        success, _ = run_command(pip_cmd)
        
    if not success:
        click.echo("❌ Failed to install Python dependencies")
        sys.exit(1)

    # Try to install npm dependencies if package.json exists
    if Path("package.json").exists():
        click.echo("Installing npm dependencies...")
        success, _ = run_command(["npm", "install"])
        if not success:
            click.echo("❌ Failed to install npm dependencies")
            sys.exit(1)

    click.echo("✅ Development environment setup complete!")
    click.echo("Activate the virtual environment with 'source .venv/bin/activate'")

@click.command()
def status():
    """Check development environment status"""
    # Check Git status
    click.echo("📊 Git Status:")
    run_command(["git", "status"], capture_output=False)

    # Check Python version
    click.echo("\n📊 Python Version:")
    run_command(["python", "--version"], capture_output=False)

    # Check if virtual environment exists
    venv_path = Path(".venv")
    if venv_path.exists():
        click.echo("✅ Virtual environment found")
    else:
        click.echo("❌ Virtual environment not found")

    # Check if npm is installed
    try:
        click.echo("\n📊 Node.js Status:")
        run_command(["npm", "--version"], capture_output=False)
        if Path("package.json").exists():
            click.echo("✅ package.json found")
        else:
            click.echo("❌ package.json not found")
    except:
        click.echo("❌ npm not installed")
