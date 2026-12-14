# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for classifiers check."""

import pytest

from pyvelocity.checks.classifiers import Classifiers
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class TestClassifiers:
    """Test for Classifiers check."""

    @staticmethod
    @pytest.mark.usefixtures("configured_tmp_path")
    @pytest.mark.parametrize(
        ("files", "expect_message", "expect_is_ok"),
        [
            (
                ["pyproject_python_success.toml", "setup_success.cfg"],
                "",
                True,
            ),
            (
                ["pyproject_python_missing_classifiers.toml", "setup_success.cfg"],
                "classifiers field is missing in [project] section of pyproject.toml",
                False,
            ),
            (
                ["pyproject_classifier_missing_requires_python.toml", "setup_success.cfg"],
                "requires-python field is missing in [project] section of pyproject.toml",
                False,
            ),
            (
                ["pyproject_classifier_mismatch_missing.toml", "setup_success.cfg"],
                (
                    "Python version classifiers don't match requires-python '>=3.10': missing classifiers: "
                    "Programming Language :: Python :: 3.12, "
                    "Programming Language :: Python :: 3.13, "
                    "Programming Language :: Python :: 3.14, "
                    "Programming Language :: Python :: 3.15"
                ),
                False,
            ),
            (
                ["pyproject_classifier_mismatch_extra.toml", "setup_success.cfg"],
                (
                    "Python version classifiers don't match requires-python '>=3.11': extra classifiers: "
                    "Programming Language :: Python :: 3.9, Programming Language :: Python :: 3.10"
                ),
                False,
            ),
            (
                ["pyproject_no_project.toml", "setup_success.cfg"],
                "Project section is missing in pyproject.toml",
                False,
            ),
            (
                ["pyproject_classifier_non_list.toml", "setup_success.cfg"],
                "classifiers field must be a list in [project] section of pyproject.toml",
                False,
            ),
            (
                ["pyproject_classifier_invalid_requires_python.toml", "setup_success.cfg"],
                "Could not parse requires-python 'invalid-version' in [project] section of pyproject.toml",
                False,
            ),
        ],
    )
    def test_classifiers_check(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
        expect_message: str,
        *,
        expect_is_ok: bool,
    ) -> None:
        """Tests classifiers check scenarios."""
        classifiers_check = Classifiers(configuration_files, configurations)
        result = classifiers_check.execute()
        assert result.message == expect_message
        assert result.is_ok == expect_is_ok

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_no_pyproject_toml(configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        """Tests case when no pyproject.toml exists."""
        classifiers_check = Classifiers(configuration_files, configurations)
        result = classifiers_check.execute()
        assert result.message == "pyproject.toml is required for classifiers check"
        assert result.is_ok is False


class TestClassifiersVersionLogic:
    """Test version parsing logic for Classifiers."""

    @staticmethod
    def test_get_classifier_python_versions() -> None:
        """Test get_classifier_python_versions extracts correct versions."""
        classifiers_check = Classifiers(None, None)  # type: ignore[arg-type]

        classifiers = [
            "Development Status :: 4 - Beta",
            "Programming Language :: Python",
            "Programming Language :: Python :: 3",
            "Programming Language :: Python :: 3.10",
            "Programming Language :: Python :: 3.11",
            "Programming Language :: Python :: 3.12",
            "Topic :: Software Development",
        ]

        versions = classifiers_check.get_classifier_python_versions(classifiers)
        expected = {"3.10", "3.11", "3.12"}
        assert versions == expected

    @staticmethod
    @pytest.mark.parametrize(
        ("classifier_versions", "requires_python", "expected"),
        [
            # 3.99 stands for a version released after LATEST_PYTHON_VERSION was last updated.
            ({"3.11", "3.99"}, ">=3.11", {"3.99"}),
            # A newer version that requires-python excludes is still reported as an extra classifier.
            ({"3.11", "3.99"}, ">=3.11,<3.99", set()),
            ({"3.11", "3.12"}, ">=3.11", set()),
        ],
    )
    def test_select_versions_newer_than_latest(
        classifier_versions: set[str],
        requires_python: str,
        expected: set[str],
    ) -> None:
        """Tests that only versions newer than LATEST_PYTHON_VERSION and allowed by requires-python are selected."""
        assert Classifiers.select_versions_newer_than_latest(classifier_versions, requires_python) == expected
