import pytest
from unittest.mock import Mock, patch, MagicMock
import subprocess
import tempfile
import os

from devkit.docker import (
    DockerError,
    check_docker_installed,
    check_tool_installed,
    build_docker_image,
    tag_docker_image,
    generate_docker_tags,
    test_docker_image as run_docker_test, # Rename to avoid pytest collection
    scan_docker_image,
    generate_sbom,
    sign_image,
    verify_image_signature,
)

class TestDockerUtilities:
    """Test Docker utility functions"""

    def test_check_docker_installed_success(self):
        """Test checking if Docker is installed (success case)"""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=0)
            assert check_docker_installed() is True

    def test_check_docker_installed_failure(self):
        """Test checking if Docker is installed (failure case)"""
        with patch('subprocess.run', side_effect=FileNotFoundError):
            assert check_docker_installed() is False

    def test_check_tool_installed(self):
        """Test checking if a tool is installed"""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=0)
            assert check_tool_installed('trivy') is True

        with patch('subprocess.run', side_effect=FileNotFoundError):
            assert check_tool_installed('nonexistent') is False


class TestDockerBuild:
    """Test Docker build functionality"""

    @patch('devkit.docker.check_docker_installed')
    @patch('os.path.exists')
    @patch('subprocess.run')
    @patch('devkit.docker.get_current_version')
    def test_build_docker_image_success(self, mock_version, mock_run, mock_exists, mock_docker):
        """Test building a Docker image successfully"""
        mock_docker.return_value = True
        mock_exists.return_value = True
        mock_version.return_value = "1.0.0"
        mock_run.return_value = Mock(returncode=0)

        result = build_docker_image(
            dockerfile_path="Dockerfile",
            image_name="test-image:latest"
        )

        assert result == "test-image:latest"
        mock_run.assert_called_once()

    @patch('devkit.docker.check_docker_installed')
    def test_build_docker_image_no_docker(self, mock_docker):
        """Test building when Docker is not installed"""
        mock_docker.return_value = False

        with pytest.raises(DockerError, match="Docker is not installed"):
            build_docker_image()
