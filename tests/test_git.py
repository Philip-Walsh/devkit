import pytest
from unittest.mock import Mock, patch
from devkit.cli.git import GitManager

class TestGitManager:
    @patch('subprocess.run')
    def test_get_current_branch(self, mock_run):
        mock_run.return_value = Mock(stdout="feature/test\n", returncode=0)
        
        manager = GitManager()
        assert manager.current_branch == "feature/test"

    @patch('subprocess.run')
    def test_check_branch_protection_main(self, mock_run):
        # We need to mock _get_current_branch for init
        mock_run.return_value = Mock(stdout="main\n", returncode=0)
        manager = GitManager()
        
        # Mock click.echo to avoid output
        with patch('click.echo'):
            assert manager.check_branch_protection("main") is False

    @patch('subprocess.run')
    def test_check_branch_protection_dev(self, mock_run):
        mock_run.return_value = Mock(stdout="feature/test\n", returncode=0)
        manager = GitManager()
        
        assert manager.check_branch_protection("dev") is True
