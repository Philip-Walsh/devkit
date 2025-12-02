import click
import sys
from devkit.versioning import (
    VersionBump,
    bump_version,
    commit_version_change,
    create_git_tag,
    get_current_version,
    push_git_tag,
    update_version_in_files,
)

@click.group()
def version():
    """Version management commands"""
    pass

@version.command()
def current():
    """Show current version"""
    version = get_current_version()
    click.echo(f"Current version: {version}")

@version.command()
@click.argument("version_type", type=click.Choice(["major", "minor", "patch"]))
@click.option("--no-commit", is_flag=True, help="Don't create a commit")
@click.option("--no-tag", is_flag=True, help="Don't create a git tag")
@click.option("--tag-message", help="Custom tag message")
@click.option("--push", is_flag=True, help="Push tag to remote repository")
def bump(version_type, no_commit, no_tag, tag_message, push):
    """Bump version (major, minor, patch)"""
    # Convert version_type to enum
    bump_type = VersionBump[version_type.upper()]

    # Get current version
    current_version = get_current_version()
    click.echo(f"Current version: {current_version}")

    # Bump version
    new_version = bump_version(current_version, bump_type)
    click.echo(f"New version: {new_version}")

    # Update version in files
    update_version_in_files(new_version)
    click.echo("✅ Updated version in files")

    # Create commit
    if not no_commit:
        commit_message = f"chore: bump version to {new_version}"
        if not commit_version_change(commit_message, bump_type):
            click.echo("❌ Failed to create version commit")
            sys.exit(1)
        click.echo(f"✅ Created version commit")

    # Create tag
    if not no_tag:
        tag_name = f"v{new_version}"
        if not tag_message:
            tag_message = f"Version {new_version}"

        if not create_git_tag(tag_name, tag_message):
            click.echo("❌ Failed to create git tag")
            sys.exit(1)
        click.echo(f"✅ Created git tag {tag_name}")

        # Push tag if requested
        if push:
            if not push_git_tag(tag_name):
                click.echo("❌ Failed to push git tag")
                sys.exit(1)
            click.echo(f"✅ Pushed tag {tag_name}")

    click.echo(f"✅ Version bumped to {new_version}")

@version.command()
@click.argument("version")
@click.option("--tag-message", help="Custom tag message")
@click.option("--push", is_flag=True, help="Push tag to remote repository")
def set(version, tag_message, push):
    """Set specific version"""
    # Validate version format
    if not version.replace(".", "").isdigit():
        click.echo(
            "❌ Invalid version format. Use semantic versioning (e.g., 1.2.3)")
        sys.exit(1)

    # Get current version
    current_version = get_current_version()
    click.echo(f"Current version: {current_version}")

    # Update version in files
    update_version_in_files(version)
    click.echo("✅ Updated version in files")

    # Create commit
    commit_message = f"chore: set version to {version}"
    if not commit_version_change(commit_message):
        click.echo("❌ Failed to create version commit")
        sys.exit(1)
    click.echo(f"✅ Created version commit")

    # Create tag
    tag_name = f"v{version}"
    if not tag_message:
        tag_message = f"Version {version}"

    if not create_git_tag(tag_name, tag_message):
        click.echo("❌ Failed to create git tag")
        sys.exit(1)
    click.echo(f"✅ Created git tag {tag_name}")

    # Push tag if requested
    if push:
        if not push_git_tag(version):
            click.echo("❌ Failed to push git tag")
            sys.exit(1)
        click.echo(f"✅ Pushed tag v{version}")

    click.echo(f"✅ Version set to {version}")
