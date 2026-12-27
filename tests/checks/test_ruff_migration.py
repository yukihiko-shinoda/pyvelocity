# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-migration check."""

import pytest

from pyvelocity.checks.ruff_migration import RuffMigration
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = "Ruff replaces isort, Black, autoflake, and pydocstyle. Migrate to Ruff, and remove: "


class TestRuffMigration:
    """Test for RuffMigration check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.isort": ('profile = "black"',)}, MESSAGE + "[tool.isort]", id="isort"),
            pytest.param({"tool.black": ()}, MESSAGE + "[tool.black]", id="black-without-options"),
            pytest.param(
                {"tool.autoflake": (), "tool.black": (), "tool.isort": (), "tool.pydocstyle": (), "tool.ruff": ()},
                MESSAGE + "[tool.isort], [tool.black], [tool.autoflake], [tool.pydocstyle]",
                id="all-with-ruff",
            ),
            # Options of Ruff's plugins, and docformatter's one for Black, aren't settings of the replaced tools.
            pytest.param(
                {
                    "tool.ruff.lint.isort": ("force-single-line = true",),
                    "tool.ruff.lint.pydocstyle": ('convention = "google"',),
                    "tool.docformatter": ("black = true",),
                },
                "",
                id="only-options-of-other-tools",
            ),
            pytest.param({}, "", id="no-tool"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports the sections of the tools which Ruff replaces."""
        result = RuffMigration(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffMigration.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_execute_without_py_project_toml(configuration_files: ConfigurationFiles) -> None:
        """Test that the check passes without pyproject.toml, which other checks report."""
        assert RuffMigration(configuration_files, Configurations(configuration_files)).execute().is_ok
