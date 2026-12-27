# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for flake8-import-sorting check."""

import pytest

from pyvelocity.checks.flake8_import_sorting import Flake8ImportSorting
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    "Flake8 H306 in hacking reports imports sorted by Ruff. "
    'Disable it by adding "H306" to extend_ignore in [tool.flake8]'
)


class TestFlake8ImportSorting:
    """Test for Flake8ImportSorting check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.flake8": (), "tool.ruff": ()}, MESSAGE, id="rule-enabled"),
            pytest.param({"tool.flake8": ('extend_ignore = ["H306"]',), "tool.ruff": ()}, "", id="rule-ignored"),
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
        """Test that the check reports when both Ruff and H306 check the order of imports."""
        result = Flake8ImportSorting(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == Flake8ImportSorting.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
