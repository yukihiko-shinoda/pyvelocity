# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-complexity check."""

import pytest

from pyvelocity.checks.ruff_complexity import RuffComplexity
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    'Ruff C901 in mccabe is not enabled. Enable it by adding "C90" to extend-select in [tool.ruff.lint], '
    "and set max-complexity in [tool.ruff.lint.mccabe] if needed"
)


class TestRuffComplexity:
    """Test for RuffComplexity check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.ruff.lint": ('extend-select = ["C90"]',)}, "", id="extend-selected"),
            pytest.param({"tool.ruff.lint": ('select = ["ALL"]',)}, "", id="all-selected"),
            pytest.param({"tool.ruff": ('select = ["C"]',)}, "", id="selected-by-top-level"),
            pytest.param({"tool.ruff.lint": ('select = ["ALL"]', 'ignore = ["C901"]')}, MESSAGE, id="ignored"),
            # Ruff's default selection doesn't include C901.
            pytest.param({"tool.ruff": ("line-length = 119",)}, MESSAGE, id="default-selection"),
            pytest.param({"tool.flake8": ("max_line_length = 109",)}, "", id="ruff-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when Ruff doesn't check complexity."""
        result = RuffComplexity(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffComplexity.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
