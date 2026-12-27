# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-pydocstyle-convention check."""

import pytest

from pyvelocity.checks.ruff_pydocstyle_convention import RuffPydocstyleConvention
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    "Ruff pydocstyle checks docstrings without a convention. "
    'Set convention in [tool.ruff.lint.pydocstyle], e.g. convention = "google"'
)


class TestRuffPydocstyleConvention:
    """Test for RuffPydocstyleConvention check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param(
                {"tool.ruff.lint": ('select = ["ALL"]',), "tool.ruff.lint.pydocstyle": ('convention = "google"',)},
                "",
                id="convention-set",
            ),
            pytest.param({"tool.ruff.lint": ('select = ["ALL"]',)}, MESSAGE, id="convention-missing"),
            pytest.param(
                {"tool.ruff": ('select = ["D"]',), "tool.ruff.pydocstyle": ('convention = "numpy"',)},
                "",
                id="convention-by-top-level",
            ),
            # Ruff's default selection includes only D419 of pydocstyle, which no convention disables.
            pytest.param({"tool.ruff": ("line-length = 119",)}, "", id="default-selection"),
            pytest.param({"tool.ruff.lint": ('select = ["D100", "D419"]',)}, "", id="rules-unaffected-by-convention"),
            pytest.param({"tool.flake8": ("max_line_length = 109",)}, "", id="ruff-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when Ruff runs pydocstyle rules without a convention."""
        result = RuffPydocstyleConvention(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffPydocstyleConvention.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
