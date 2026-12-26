# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for line length check."""

import pytest

from pyvelocity.checks.line_length import Flake8Parameter
from pyvelocity.checks.line_length import LineLength
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.files.sections import ConfigurationFileParameter


class TestLineLength:
    """Test for LineLength check."""

    @staticmethod
    @pytest.mark.usefixtures("configured_tmp_path")
    @pytest.mark.parametrize(
        ("files", "expect_message", "expect_is_ok"),
        [
            # Pylint's default max-line-length 100 is ignored since line-too-long is disabled.
            (["pyproject_line_length_flake8_109.toml"], "", True),
            # flake8 selects codes by prefix, case-insensitively, from a comma-separated string as well.
            (["pyproject_line_length_flake8_b950_selected_by_string.toml"], "", True),
            (
                ["pyproject_line_length_flake8_b950_not_selected.toml"],
                'B950 in flake8-bugbear is not enabled. Enable it by adding "B9" to extend_select in [tool.flake8]',
                False,
            ),
            (
                ["pyproject_line_length_flake8_108.toml"],
                (
                    "Line length are not consistent.\n"
                    "\tMost common = 119\n"
                    "\tpyproject.toml tool.flake8 max-line-length = 108 (B950 in flake8-bugbear allows up to: 118)"
                ),
                False,
            ),
            (
                ["pyproject_line_length_pylint_line_too_long_enabled.toml"],
                (
                    "Pylint line-too-long is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "line-too-long" to disable in [tool.pylint]'
                ),
                False,
            ),
            (
                ["pyproject_line_length_pylint_max_line_length_unused.toml"],
                (
                    "pyproject.toml tool.pylint.format max-line-length = 119 is unused "
                    "since Pylint line-too-long is disabled. Remove it"
                ),
                False,
            ),
            # Options in [tool.ruff.lint] take precedence over their deprecated forms in [tool.ruff].
            (["pyproject_line_length_e501_ignored.toml"], "", True),
            (
                ["pyproject_line_length_ruff_e501_enabled.toml"],
                (
                    "Ruff E501 is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "E501" to ignore in [tool.ruff.lint]'
                ),
                False,
            ),
            (
                ["pyproject_line_length_ruff_e501_enabled_by_top_level.toml"],
                (
                    "Ruff E501 is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "E501" to ignore in [tool.ruff.lint]'
                ),
                False,
            ),
            (
                ["pyproject_line_length_flake8_e501_enabled.toml"],
                (
                    "Flake8 E501 is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "E501" to extend_ignore in [tool.flake8]'
                ),
                False,
            ),
        ],
    )
    def test_execute(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
        expect_message: str,
        *,
        expect_is_ok: bool,
    ) -> None:
        """Tests that flake8 max_line_length is compared by the longest line B950 allows."""
        result = LineLength(configuration_files, configurations).execute()
        assert result.message == expect_message
        assert result.is_ok == expect_is_ok


class TestFlake8Parameter:
    """Test for Flake8Parameter."""

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    @pytest.mark.parametrize(
        ("max_line_length", "expected"),
        [
            (79, 86),
            (80, 88),
            (108, 118),
            (109, 119),
            (110, 121),
        ],
    )
    def test_calculate_bugbear_b950_max_allowed(
        configurations: Configurations,
        max_line_length: int,
        expected: int,
    ) -> None:
        """Tests that the value is the floor of max_line_length * 1.1, the longest line B950 allows."""
        default = configurations.flake8.max_line_length
        parameter = Flake8Parameter(ConfigurationFileParameter(default.where, default.name, max_line_length))
        assert parameter.calculate_bugbear_b950_max_allowed() == expected
