# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-external check."""

import pytest

from pyvelocity.checks.ruff_external import RuffExternal
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE_PREFIX = 'Ruff RUF100 removes "# noqa" comments for Flake8 plugins as unused. Keep them by adding '
MESSAGE_SUFFIX = " to external in [tool.ruff.lint]"


class TestRuffExternal:
    """Test for RuffExternal check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("ruff_external_py_project_toml")
    @pytest.mark.parametrize(
        ("ruff_external_py_project_toml", "expect_message"),
        [
            pytest.param({}, "", id="all-external"),
            # Ruff's default selection doesn't include RUF100, so no `# noqa` comment is removed.
            pytest.param({"tool.ruff.lint": ("external = []",)}, "", id="ruff-unused-noqa-disabled"),
            pytest.param({"tool.flake8": None, "tool.ruff.lint": ('select = ["ALL"]',)}, "", id="flake8-not-used"),
            pytest.param(
                {"tool.ruff.lint": ('select = ["ALL"]',)},
                MESSAGE_PREFIX + '"B950", "H", "DUO"' + MESSAGE_SUFFIX,
                id="external-missing",
            ),
            pytest.param(
                {"tool.ruff.lint": ('extend-select = ["RUF100"]', 'external = ["H"]')},
                MESSAGE_PREFIX + '"B950", "DUO"' + MESSAGE_SUFFIX,
                id="ruff-unused-noqa-extend-selected",
            ),
            pytest.param(
                {"tool.flake8": ("max_line_length = 109",), "tool.ruff.lint": ('select = ["ALL"]', "external = []")},
                MESSAGE_PREFIX + '"H", "DUO"' + MESSAGE_SUFFIX,
                id="flake8-b950-not-selected",
            ),
            pytest.param(
                {
                    "tool.flake8": ('extend_select = ["B9"]', 'extend_ignore = ["B950", "H", "DUO"]'),
                    "tool.ruff.lint": ('select = ["ALL"]', "external = []"),
                },
                "",
                id="flake8-plugins-ignored",
            ),
            # lint.external lists code prefixes, so "H3" doesn't cover every code of hacking.
            pytest.param(
                {"tool.ruff.lint": ('select = ["ALL"]', 'external = ["b9", "DUO", "H3"]')},
                MESSAGE_PREFIX + '"H"' + MESSAGE_SUFFIX,
                id="external-by-prefix",
            ),
            pytest.param(
                {"tool.ruff.lint": None, "tool.ruff": ('select = ["ALL"]', 'external = ["B950", "DUO", "H"]')},
                "",
                id="external-by-top-level",
            ),
        ],
        indirect=["ruff_external_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports the Flake8 plugin codes missing from lint.external."""
        result = RuffExternal(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffExternal.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
