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
            (["pyproject_line_length_flake8_109.toml"], "", True),
            (
                ["pyproject_line_length_flake8_108.toml"],
                (
                    "Line length are not consistent.\n"
                    "\tMost common = 119\n"
                    "\tpyproject.toml tool.flake8 max-line-length = 108 (B950 in flake8-bugbear allows up to: 118)"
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
