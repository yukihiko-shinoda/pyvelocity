# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-force-single-line check."""

import pytest

from pyvelocity.checks.ruff_force_single_line import RuffForceSingleLine
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    "Ruff combines imports into one line, which Flake8 H301 in hacking reports. "
    'Set force-single-line = true in [tool.ruff.lint.isort], or add "H301" to extend_ignore in [tool.flake8]'
)


class TestRuffForceSingleLine:
    """Test for RuffForceSingleLine check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.flake8": (), "tool.ruff.lint.isort": ("force-single-line = true",)}, "", id="forced"),
            pytest.param(
                {"tool.flake8": (), "tool.ruff.isort": ("force-single-line = true",)},
                "",
                id="forced-by-top-level",
            ),
            pytest.param({"tool.flake8": (), "tool.ruff": ()}, MESSAGE, id="missing"),
            pytest.param(
                {"tool.flake8": (), "tool.ruff.lint.isort": ("force-single-line = false",)},
                MESSAGE,
                id="not-forced",
            ),
            pytest.param(
                {"tool.flake8": ('extend_ignore = ["H301"]',), "tool.ruff.lint.isort": ("force-single-line = true",)},
                "",
                id="forced-and-rule-ignored",
            ),
            pytest.param({"tool.flake8": ('extend_ignore = ["H301"]',), "tool.ruff": ()}, "", id="rule-ignored"),
            pytest.param({"tool.flake8": ('select = ["E"]',), "tool.ruff": ()}, "", id="rule-not-selected"),
            pytest.param(
                {"tool.flake8": (), "tool.ruff.lint": ('ignore = ["I"]',)},
                "",
                id="ruff-not-sorting-imports",
            ),
            pytest.param({"tool.flake8": ()}, "", id="ruff-not-used"),
            pytest.param({"tool.ruff": ()}, "", id="flake8-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when Ruff combines imports that H301 requires on separate lines."""
        result = RuffForceSingleLine(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffForceSingleLine.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
