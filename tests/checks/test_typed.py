# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for typed check."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest

from pyvelocity.checks.typed import Typed
from pyvelocity.checks.typed import TypingClassifierValidator
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.files.py_project_toml import PyProjectToml

if TYPE_CHECKING:
    from pyvelocity.checks import Result


class TestTyped:
    """Test for Typed check."""

    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "packages", "py_typed_files", "expect_message", "expect_is_ok"),
        [
            pytest.param(
                {
                    "project": ('classifiers = ["Typing :: Typed"]',),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ["testpackage"],
                ["testpackage/py.typed"],
                "",
                True,
                id="typed",
            ),
            pytest.param(
                {"tool.setuptools": ()},
                ["testpackage"],
                ["testpackage/py.typed"],
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                False,
                id="package-data-and-classifier-missing",
            ),
            pytest.param(
                {"tool.setuptools.package-data": ('"*" = ["data.txt"]',)},
                ["testpackage"],
                ["testpackage/py.typed"],
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                False,
                id="package-data-without-py-typed",
            ),
            pytest.param(
                {
                    "project": ('classifiers = ["Typing :: Typed"]',),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ["testpackage"],
                [],
                "Missing py.typed files in package directories",
                False,
                id="py-typed-files-missing",
            ),
            pytest.param(
                {"tool.setuptools": ('package-data = ["py.typed"]',)},
                ["testpackage"],
                ["testpackage/py.typed"],
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                False,
                id="package-data-not-table",
            ),
            pytest.param(
                {
                    "project": ('classifiers = ["Development Status :: 4 - Beta"]',),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ["testpackage"],
                ["testpackage/py.typed"],
                'Missing "Typing :: Typed" classifier in pyproject.toml',
                False,
                id="classifier-missing",
            ),
            pytest.param(
                {"tool.setuptools": ()},
                ["testpackage"],
                [],
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    "Missing py.typed files in package directories\n"
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                False,
                id="everything-missing",
            ),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_typed_check(
        self,
        expect_message: str,
        packages: list[str],
        py_typed_files: list[str],
        *,
        expect_is_ok: bool,
    ) -> None:
        """Tests typed check scenarios."""
        self._create_test_files(py_typed_files)

        try:
            result = self._execute_typed_check_with_mock(packages)
            assert result.message == expect_message
            assert result.is_ok == expect_is_ok
        finally:
            self._cleanup_test_files(py_typed_files)

    def _create_test_files(self, py_typed_files: list[str]) -> None:
        """Create py.typed test files."""
        for py_typed_file in py_typed_files:
            file_path = Path(py_typed_file)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text("", encoding="utf-8")

    def _execute_typed_check_with_mock(self, packages: list[str]) -> Result:
        """Execute typed check with mocked packages."""
        with patch("pyvelocity.checks.typed.Setuptools") as mock_setuptools:
            mock_instance = mock_setuptools.return_value
            mock_instance.packages = packages
            configuration_files = ConfigurationFiles()
            configurations = Configurations(configuration_files)
            typed_check = Typed(configuration_files, configurations)
            return typed_check.execute()

    def _cleanup_test_files(self, py_typed_files: list[str]) -> None:
        """Clean up created test files."""
        for py_typed_file in py_typed_files:
            file_path = Path(py_typed_file)
            if file_path.exists():
                file_path.unlink()
                # Remove directory if empty
                if file_path.parent.exists() and not any(file_path.parent.iterdir()):
                    file_path.parent.rmdir()

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_no_pyproject_toml(configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        """Tests case when no pyproject.toml exists."""
        with patch("pyvelocity.checks.typed.Setuptools") as mock_setuptools:
            mock_instance = mock_setuptools.return_value
            mock_instance.packages = ["testpackage"]
            typed_check = Typed(configuration_files, configurations)
            result = typed_check.execute()
            assert 'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration' in result.message
            assert result.is_ok is False

    @staticmethod
    def test_package_discovery_failure(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
    ) -> None:
        """Tests case when package discovery fails."""
        with patch("pyvelocity.checks.typed.Setuptools", side_effect=RuntimeError("Discovery failed")):
            typed_check = Typed(configuration_files, configurations)
            result = typed_check.execute()
            # Should fail due to package discovery failure
            assert "Missing py.typed files in package directories" in result.message
            assert result.is_ok is False


class TestTypingClassifierValidator:
    """Test for TypingClassifierValidator."""

    @staticmethod
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_value", "expect_present"),
        [
            pytest.param({"tool.ruff": ()}, None, False, id="project-missing"),
            pytest.param({"project": ()}, None, False, id="classifiers-missing"),
            pytest.param({"project": ('classifiers = "not-a-list"',)}, "not-a-list", False, id="classifiers-not-list"),
            pytest.param({"project": ("classifiers = []",)}, [], False, id="classifiers-empty"),
            pytest.param(
                {"project": ('classifiers = ["License :: OSI Approved"]',)},
                ["License :: OSI Approved"],
                False,
                id="another-classifier",
            ),
            pytest.param(
                {"project": ('classifiers = ["License :: OSI Approved", "Typing :: Typed"]',)},
                ["License :: OSI Approved", "Typing :: Typed"],
                True,
                id="typing-classifier",
            ),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test(sections_py_project_toml: Path, expect_value: object, *, expect_present: bool) -> None:
        """Test the value of classifiers, and whether it has the typing classifier."""
        validator = TypingClassifierValidator(PyProjectToml(sections_py_project_toml))
        assert validator.classifiers_value == expect_value
        assert validator.is_typing_classifier_present() is expect_present

    @staticmethod
    def test_no_pyproject_toml() -> None:
        """Test case when no pyproject.toml exists."""
        validator = TypingClassifierValidator(None)
        assert validator.classifiers_value is None
        assert validator.is_typing_classifier_present() is False
