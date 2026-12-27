# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for typed check."""

from pathlib import Path

import pytest

from pyvelocity.checks.typed import Typed
from pyvelocity.checks.typed import TypingClassifierValidator
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.files.py_project_toml import PyProjectToml

# Fields that setuptools requires to accept pyproject.toml.
PROJECT = ('name = "package"', 'version = "0.1.0"')


class TestTyped:
    """Test for Typed check."""

    @staticmethod
    # usefixtures sets the fixtures up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml", "empty_files")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "empty_files", "expect_message"),
        [
            pytest.param(
                {
                    "project": (*PROJECT, 'classifiers = ["Typing :: Typed"]'),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ("package/__init__.py", "package/py.typed"),
                "",
                id="typed",
            ),
            pytest.param(
                {"project": PROJECT, "tool.setuptools": ()},
                ("package/__init__.py", "package/py.typed"),
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                id="package-data-and-classifier-missing",
            ),
            pytest.param(
                {"project": PROJECT, "tool.setuptools.package-data": ('"*" = ["data.txt"]',)},
                ("package/__init__.py", "package/py.typed"),
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                id="package-data-without-py-typed",
            ),
            pytest.param(
                {
                    "project": (*PROJECT, 'classifiers = ["Typing :: Typed"]'),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ("package/__init__.py",),
                "Missing py.typed files in package directories",
                id="py-typed-files-missing",
            ),
            pytest.param(
                {
                    "project": (*PROJECT, 'classifiers = ["Typing :: Typed"]'),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                (),
                "Missing py.typed files in package directories",
                id="package-missing",
            ),
            # setuptools refuses to discover several top-level packages in a flat layout.
            pytest.param(
                {
                    "project": (*PROJECT, 'classifiers = ["Typing :: Typed"]'),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ("package/py.typed", "package/__init__.py", "another/__init__.py"),
                "Missing py.typed files in package directories",
                id="packages-ambiguous",
            ),
            # setuptools rejects this pyproject.toml, so the packages can't be discovered.
            pytest.param(
                {"project": PROJECT, "tool.setuptools": ('package-data = ["py.typed"]',)},
                ("package/__init__.py", "package/py.typed"),
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    "Missing py.typed files in package directories\n"
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                id="package-data-not-table",
            ),
            # setuptools rejects this pyproject.toml, so the packages can't be discovered.
            pytest.param(
                {
                    "project": ('name = "package"', 'classifiers = ["Typing :: Typed"]'),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ("package/__init__.py", "package/py.typed"),
                "Missing py.typed files in package directories",
                id="version-missing",
            ),
            pytest.param(
                {
                    "project": (*PROJECT, 'classifiers = ["Development Status :: 4 - Beta"]'),
                    "tool.setuptools.package-data": ('"*" = ["py.typed"]',),
                },
                ("package/__init__.py", "package/py.typed"),
                'Missing "Typing :: Typed" classifier in pyproject.toml',
                id="classifier-missing",
            ),
            pytest.param(
                {"project": PROJECT, "tool.setuptools": ()},
                ("package/__init__.py",),
                (
                    'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
                    "Missing py.typed files in package directories\n"
                    'Missing "Typing :: Typed" classifier in pyproject.toml'
                ),
                id="everything-missing",
            ),
        ],
        indirect=["sections_py_project_toml", "empty_files"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports each missing declaration of a typed package."""
        result = Typed(configuration_files, Configurations(configuration_files)).execute()
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)

    @staticmethod
    @pytest.mark.usefixtures("empty_files")
    @pytest.mark.parametrize("empty_files", [("package/__init__.py", "package/py.typed")], indirect=True)
    def test_no_pyproject_toml(configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        """Tests case when no pyproject.toml exists."""
        result = Typed(configuration_files, configurations).execute()
        assert result.message == (
            'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
            'Missing "Typing :: Typed" classifier in pyproject.toml'
        )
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
