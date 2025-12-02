import click
import json
import sys
from pathlib import Path

from devkit.versioning import get_current_version

try:
    from devkit.docker import (
        DockerError,
        build_docker_image,
        check_docker_installed,
        generate_docker_tags,
        generate_sbom,
        push_docker_image,
        scan_docker_image,
        secure_pipeline,
        sign_image,
        tag_docker_image,
        test_docker_image,
        verify_image_signature,
    )
    DOCKER_AVAILABLE = True
except ImportError:
    DOCKER_AVAILABLE = False


@click.group()
def docker():
    """Docker image management"""
    if not DOCKER_AVAILABLE:
        click.echo("❌ Docker functionality not available.")
        click.echo("Make sure the docker module is installed.")
        sys.exit(1)

    if not check_docker_installed():
        click.echo("❌ Docker is not installed or not in PATH.")
        sys.exit(1)


@docker.command()
@click.option("--dockerfile", default="Dockerfile", help="Path to Dockerfile")
@click.option("--context", default=".", help="Path to build context")
@click.option("--name", help="Name for the image (default: project name)")
@click.option("--no-cache", is_flag=True, help="Disable Docker build cache")
@click.option("--platform", help="Target platform (e.g., linux/amd64)")
def build(dockerfile, context, name, no_cache, platform):
    """Build Docker image"""
    try:
        # Use project name if name not provided
        if not name:
            project_name = Path.cwd().name
            version = get_current_version()
            name = f"{project_name}:{version}"

        click.echo(f"🔨 Building Docker image {name}...")

        image_name = build_docker_image(
            dockerfile_path=dockerfile,
            context_path=context,
            image_name=name,
            cache=not no_cache,
            platform=platform
        )

        click.echo(f"✅ Built Docker image: {image_name}")
        return image_name
    except DockerError as e:
        click.echo(f"❌ {e}")
        sys.exit(1)


@docker.command()
@click.argument("source_image")
@click.argument("registry_path")
@click.option("--push", is_flag=True, help="Push images to registry")
@click.option("--no-latest", is_flag=True, help="Don't include latest tag")
@click.option("--chainguard", is_flag=True, help="Include Chainguard-specific tags")
def tag(source_image, registry_path, push, no_latest, chainguard):
    """Tag Docker image with semantic versions"""
    try:
        # Get version from the current package
        version = get_current_version()

        # Generate tags
        tags = generate_docker_tags(
            registry_path,
            version,
            include_latest=not no_latest,
            chainguard_tags=chainguard
        )

        click.echo(f"🔖 Tagging Docker image {source_image} with:")
        for tag in tags:
            click.echo(f"  - {tag}")

        # Tag the images
        tagged_images = tag_docker_image(source_image, tags)

        if not tagged_images:
            click.echo("❌ Failed to tag any images")
            sys.exit(1)

        click.echo(f"✅ Tagged {len(tagged_images)} Docker images")

        # Push images if requested
        if push:
            click.echo("🚀 Pushing images to registry...")
            pushed_images = push_docker_image(tags)

            if not pushed_images:
                click.echo("❌ Failed to push any images")
                sys.exit(1)

            click.echo(f"✅ Pushed {len(pushed_images)} Docker images")

    except DockerError as e:
        click.echo(f"❌ {e}")
        sys.exit(1)


@docker.command()
@click.option("--dockerfile", default="Dockerfile", help="Path to Dockerfile")
@click.option("--context", default=".", help="Path to build context")
@click.option("--registry", help="Docker registry path (e.g., username/repo)")
@click.option("--no-cache", is_flag=True, help="Disable Docker build cache")
@click.option("--no-latest", is_flag=True, help="Don't include latest tag")
@click.option("--push", is_flag=True, help="Push images to registry")
@click.option("--chainguard", is_flag=True, help="Include Chainguard-specific tags")
@click.option("--platform", help="Target platform (e.g., linux/amd64)")
@click.option("--test", is_flag=True, help="Test the image after building")
def release(dockerfile, context, registry, no_cache, no_latest, push, chainguard, platform, test):
    """Build, tag and optionally push Docker image"""
    try:
        # Get version
        version = get_current_version()

        # Use project name if registry not provided
        if not registry:
            registry = Path.cwd().name

        # First build the image
        image_name = f"{registry}:{version}"
        click.echo(f"🔨 Building Docker image {image_name}...")

        built_image = build_docker_image(
            dockerfile_path=dockerfile,
            context_path=context,
            image_name=image_name,
            cache=not no_cache,
            platform=platform
        )

        click.echo(f"✅ Built Docker image: {built_image}")

        # Test the image if requested
        if test:
            click.echo(f"🧪 Testing Docker image {built_image}...")
            success, output = test_docker_image(built_image)
            if not success:
                click.echo(f"❌ Docker image test failed: {output}")
                sys.exit(1)
            click.echo(f"✅ Docker image test passed")
            click.echo(output)

        # Generate tags
        tags = generate_docker_tags(
            registry,
            version,
            include_latest=not no_latest,
            chainguard_tags=chainguard
        )

        # Filter out the main tag which is already built
        tags = [tag for tag in tags if tag != built_image]

        if tags:
            click.echo(f"🔖 Tagging Docker image with additional tags:")
            for tag in tags:
                click.echo(f"  - {tag}")

            # Tag the images
            tagged_images = tag_docker_image(built_image, tags)

            if not tagged_images:
                click.echo("❌ Failed to tag any images")
                sys.exit(1)

            click.echo(
                f"✅ Tagged {len(tagged_images)} additional Docker images")

        # Push images if requested
        if push:
            # Include the built image in the push
            all_tags = [built_image] + tags

            click.echo("🚀 Pushing images to registry...")
            pushed_images = push_docker_image(all_tags)

            if not pushed_images:
                click.echo("❌ Failed to push any images")
                sys.exit(1)

            click.echo(f"✅ Pushed {len(pushed_images)} Docker images")

    except DockerError as e:
        click.echo(f"❌ {e}")
        sys.exit(1)


@docker.command()
@click.argument("image_name")
@click.option("--command", "-c", help="Command to run in the container")
def test(image_name, command):
    """Test a Docker image by running it with a command"""
    try:
        click.echo(f"🧪 Testing Docker image {image_name}...")

        test_cmd = None
        if command:
            test_cmd = command.split()

        success, output = test_docker_image(image_name, test_cmd)
        if not success:
            click.echo(f"❌ Docker image test failed: {output}")
            sys.exit(1)

        click.echo(f"✅ Docker image test passed")
        click.echo(output)
    except DockerError as e:
        click.echo(f"❌ {e}")
        sys.exit(1)


@docker.command()
@click.argument("image_name")
@click.option("--output", "-o", type=click.Choice(["text", "json"]), default="text",
              help="Output format")
def scan(image_name, output):
    """Scan a Docker image for vulnerabilities"""
    try:
        click.echo(
            f"🔍 Scanning Docker image {image_name} for vulnerabilities...")

        success, scan_results = scan_docker_image(
            image_name, output_format=output)

        if output == "json":
            # For JSON output, print the formatted result
            click.echo(json.dumps(scan_results, indent=2))
        else:
            # For text output, just print the result directly
            click.echo(scan_results)

        # Exit with appropriate code
        if not success:
            click.echo("❌ Critical vulnerabilities found!")
            sys.exit(1)
        else:
            click.echo("✅ No critical vulnerabilities found")
    except DockerError as e:
        click.echo(f"❌ {e}")
        sys.exit(1)


@docker.command()
@click.argument("image_name")
@click.option("--output-file", "-o", help="Output file path for SBOM")
@click.option("--format", "-f", default="spdx-json",
              type=click.Choice(["spdx-json", "cyclonedx-json"]),
              help="SBOM format")
def sbom(image_name, output_file, format):
    """Generate SBOM for a Docker image"""
    try:
        click.echo(f"📄 Generating SBOM for {image_name}...")

        success, output = generate_sbom(image_name, output_file, format)

        if not success:
            click.echo(f"❌ SBOM generation failed: {output}")
            sys.exit(1)

        click.echo(f"✅ SBOM generated: {output}")
    except Exception as e:
        click.echo(f"❌ Error generating SBOM: {e}")
        sys.exit(1)


@docker.command()
@click.argument("image_name")
@click.option("--key", "-k", help="Path to Cosign private key")
def sign(image_name, key):
    """Sign a Docker image with Cosign"""
    try:
        click.echo(f"🔏 Signing image {image_name}...")

        success, output = sign_image(image_name, key)

        if not success:
            click.echo(f"❌ Image signing failed: {output}")
            sys.exit(1)

        click.echo(f"✅ Image signed successfully")
    except Exception as e:
        click.echo(f"❌ Error signing image: {e}")
        sys.exit(1)


@docker.command()
@click.argument("image_name")
@click.option("--key", "-k", help="Path to Cosign public key")
def verify(image_name, key):
    """Verify a Docker image signature"""
    try:
        click.echo(f"🔍 Verifying signature for {image_name}...")

        success, output = verify_image_signature(image_name, key)

        if not success:
            click.echo(f"❌ Signature verification failed: {output}")
            sys.exit(1)

        click.echo(f"✅ Signature verified successfully")
        click.echo(output)
    except Exception as e:
        click.echo(f"❌ Error verifying signature: {e}")
        sys.exit(1)


@docker.command()
@click.option("--dockerfile", default="Dockerfile", help="Path to Dockerfile")
@click.option("--context", default=".", help="Path to build context")
@click.option("--name", help="Name for the image (default: project name)")
@click.option("--registry", help="Container registry path (e.g., username/repo)")
@click.option("--build-args", help="Build arguments (key=value,key2=value2)")
@click.option("--policy", "-p", multiple=True, help="Path(s) to Kyverno policy file(s)")
@click.option("--k8s-manifest", help="Path to Kubernetes manifest to check")
@click.option("--signing-key", help="Path to Cosign signing key")
@click.option("--push", is_flag=True, help="Push to registry")
@click.option("--json", "json_output", is_flag=True, help="Output results as JSON")
def secure(dockerfile, context, name, registry, build_args, policy, k8s_manifest, signing_key, push, json_output):
    """Run a complete secure delivery pipeline"""
    try:
        # Parse build args if provided
        build_args_dict = {}
        if build_args:
            for arg_pair in build_args.split(","):
                key, value = arg_pair.split("=", 1)
                build_args_dict[key] = value

        # Generate name if not provided
        if not name:
            project_name = Path.cwd().name
            version = get_current_version()
            name = f"{project_name}:{version}"

        # Convert policy list to None if empty
        policy_files = list(policy) if policy else None

        click.echo("🔒 Running secure delivery pipeline...")

        # Run the secure pipeline
        results = secure_pipeline(
            dockerfile_path=dockerfile,
            context_path=context,
            image_name=name,
            registry=registry,
            build_args=build_args_dict,
            policy_files=policy_files,
            k8s_manifest=k8s_manifest,
            signing_key=signing_key,
            push=push
        )

        # Output results
        if json_output:
            click.echo(json.dumps(results, indent=2))
        else:
            # Summary already printed by secure_pipeline function
            pass

        # Exit with error if any critical step failed
        if not results["build"]["success"]:
            sys.exit(1)
        if "scan" in results and not results["scan"]["success"]:
            sys.exit(1)
        if "policy" in results and not results["policy"]["success"]:
            sys.exit(1)

        click.echo("✅ Secure delivery pipeline completed successfully!")
    except Exception as e:
        click.echo(f"❌ Secure pipeline failed: {str(e)}")
        sys.exit(1)
