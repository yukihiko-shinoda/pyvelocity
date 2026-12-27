# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for aggregation.py."""

from pathlib import Path

import pytest

from pyvelocity.checks.aggregation import Checks
from pyvelocity.checks.aggregation import Results
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from tests.expected_messages import MESSAGE_ERROR


class TestChecks:
    """Test for Checks."""

    @staticmethod
    @pytest.mark.usefixtures("configured_tmp_path")
    @pytest.mark.parametrize(
        ("files", "expect_message", "expect_is_ok"),
        [
            (["pyproject_success.toml", "README_success.md"], "", True),
            (
                ["pyproject_error.toml"],
                MESSAGE_ERROR,
                False,
            ),
        ],
    )
    def test(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
        expect_message: str,
        *,
        expect_is_ok: bool,
    ) -> None:
        """Tests general case."""
        results = Results(list(Checks(configuration_files, configurations).execute()))
        assert results.message == expect_message
        assert results.is_ok == expect_is_ok

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_no_py_project_toml(configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        """Tests case when no pyproject.toml."""
        results = Results(list(Checks(configuration_files, configurations).execute()))
        assert results.message == (
            "It's recommended to use pyproject.toml to gather settings for project.\n"
            "pyproject.toml is required for readme check\n"
            "pyproject.toml is required for requires-python check\n"
            "pyproject.toml is required for classifiers check\n"
            "pyproject.toml is required for zip-safe-false check\n"
            'Missing tool.setuptools.package-data "*" = ["py.typed"] configuration\n'
            "Missing py.typed files in package directories\n"
            'Missing "Typing :: Typed" classifier in pyproject.toml\n'
            "pyproject.toml is required for keywords check\n"
            "README.md file not found"
        )
        assert results.is_ok is False

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_legacy_setup_files_detected(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
    ) -> None:
        """Tests case when legacy setup files are detected."""
        # Create a setup.cfg file to trigger the legacy-setup-files check
        Path("setup.cfg").touch()

        results = Results(list(Checks(configuration_files, configurations).execute()))
        assert "Legacy setup files found: setup.cfg. Use pyproject.toml instead." in results.message
        assert results.is_ok is False
