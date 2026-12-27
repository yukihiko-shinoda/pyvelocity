# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for requires_python check."""

import pytest

from pyvelocity.checks.requires_python import RequiresPython
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class TestRequiresPython:
    """Test for RequiresPython check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message", "expect_is_ok"),
        [
            pytest.param(
                {"project": ('requires-python = ">=3.8"',)},
                "",
                True,
                id="latest-supported",
            ),
            pytest.param(
                {"project": ()},
                "requires-python field is missing in [project] section of pyproject.toml",
                False,
                id="requires-python-missing",
            ),
            pytest.param(
                {"project": ('requires-python = ">=3.16"',)},
                (
                    "requires-python should support Python 3.15, "
                    "but found '>=3.16' in [project] section of pyproject.toml"
                ),
                False,
                id="latest-unsupported",
            ),
            pytest.param(
                {"tool.ruff": ()},
                "Project section is missing in pyproject.toml",
                False,
                id="project-missing",
            ),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_requires_python_check(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
        expect_message: str,
        *,
        expect_is_ok: bool,
    ) -> None:
        """Tests requires-python check scenarios."""
        requires_python_check = RequiresPython(configuration_files, configurations)
        result = requires_python_check.execute()
        assert result.message == expect_message
        assert result.is_ok == expect_is_ok

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_no_pyproject_toml(configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        """Tests case when no pyproject.toml exists."""
        requires_python_check = RequiresPython(configuration_files, configurations)
        result = requires_python_check.execute()
        assert result.message == "pyproject.toml is required for requires-python check"
        assert result.is_ok is False


class TestRequiresPythonVersionLogic:
    """Test version parsing logic for RequiresPython."""

    @staticmethod
    @pytest.mark.parametrize(
        ("requires_python_spec", "expected_supports_latest"),
        [
            # Should support 3.15
            (">=3.8", True),
            (">=3.15", True),
            (">=3.8,<4.0", True),
            ("~=3.15", True),
            ("3.15", True),
            # Should not support 3.15
            (">=3.16", False),
            (">=3.8,<3.15", False),
            ("~=3.14", False),
            ("3.14", False),
            ("invalid", False),
        ],
    )
    def test_supports_latest_python_various_formats(
        requires_python_spec: str,
        *,
        expected_supports_latest: bool,
    ) -> None:
        """Test supports_latest_python with various version formats."""
        requires_python_check = RequiresPython(None, None)  # type: ignore[arg-type]
        assert requires_python_check.supports_latest_python(requires_python_spec) is expected_supports_latest

    @staticmethod
    @pytest.mark.parametrize(
        ("requires_python_spec", "expected_supports_latest"),
        [
            # Test case triggering line 58: >= present but regex doesn't match in _check_greater_equal_support
            (">=invalid", False),
            # Test case triggering line 73: no < match found in _check_upper_bound_support
            # Creates a spec with < but invalid format that doesn't match regex
            (">=3.8,<invalid", True),
            # Test case triggering line 82: ~= present but regex doesn't match in _check_compatible_release_support
            ("~=invalid", False),
        ],
    )
    def test_edge_cases_through_public_method(
        requires_python_spec: str,
        *,
        expected_supports_latest: bool,
    ) -> None:
        """Test edge cases by calling public method that triggers protected method paths."""
        requires_python_check = RequiresPython(None, None)  # type: ignore[arg-type]
        result = requires_python_check.supports_latest_python(requires_python_spec)
        assert result is expected_supports_latest
