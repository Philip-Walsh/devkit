import pytest
from unittest.mock import Mock, patch
import devkit.versioning
from devkit.versioning import (
    VersionBump,
    bump_version,
    parse_semantic_version,
)

class TestVersioning:
    def test_parse_semantic_version(self):
        assert parse_semantic_version("1.2.3") == (1, 2, 3)
        assert parse_semantic_version("0.0.1") == (0, 0, 1)
        
        with pytest.raises(ValueError):
            parse_semantic_version("invalid")

    def test_bump_version(self):
        assert bump_version("1.2.3", VersionBump.MAJOR) == "2.0.0"
        assert bump_version("1.2.3", VersionBump.MINOR) == "1.3.0"
        assert bump_version("1.2.3", VersionBump.PATCH) == "1.2.4"

    @patch('devkit.versioning.get_current_version')
    def test_get_current_version_mock(self, mock_get):
        mock_get.return_value = "1.0.0"
        # Call the function from the module to ensure the patch applies
        assert devkit.versioning.get_current_version() == "1.0.0"
