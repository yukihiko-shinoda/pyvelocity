# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-fixable-import-sorting check."""

import pytest

from pyvelocity.checks.ruff_fixable_import_sorting import RuffFixableImportSorting
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    "Ruff reports unsorted imports (I001) but doesn't fix them. "
    'Include "I" in fixable, and remove it from unfixable, in [tool.ruff.lint]'
)
MESSAGE_UNSAFE = (
    "Ruff reports unsorted imports (I001) but fixes them only with --unsafe-fixes. "
    'Remove "I" from extend-unsafe-fixes, or add "I" to extend-safe-fixes when extend-unsafe-fixes has "ALL", '
    "in [tool.ruff.lint]"
)


class TestRuffFixableImportSorting:
    """Test for RuffFixableImportSorting check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            # Ruff enables I001 and fixes every rule by default.
            pytest.param({"tool.ruff": ("line-length = 119",)}, "", id="default"),
            pytest.param({"tool.ruff.lint": ('fixable = ["F", "I"]',)}, "", id="fixable"),
            pytest.param({"tool.ruff.lint": ('fixable = ["F"]',)}, MESSAGE, id="not-in-fixable"),
            pytest.param({"tool.ruff.lint": ("fixable = []",)}, MESSAGE, id="fixable-empty"),
            pytest.param({"tool.ruff.lint": ('fixable = ["F"]', 'extend-fixable = ["I"]')}, "", id="extend-fixable"),
            pytest.param({"tool.ruff.lint": ('unfixable = ["I001"]',)}, MESSAGE, id="unfixable"),
            pytest.param({"tool.ruff.lint": ('extend-unfixable = ["I"]',)}, MESSAGE, id="extend-unfixable"),
            pytest.param({"tool.ruff.lint": ('fixable = ["I"]', 'unfixable = ["I"]')}, MESSAGE, id="unfixable-tie"),
            pytest.param({"tool.ruff.lint": ('fixable = ["I"]', 'unfixable = ["ALL"]')}, "", id="fixable-specific"),
            pytest.param({"tool.ruff": ('unfixable = ["I"]',)}, MESSAGE, id="unfixable-by-top-level"),
            pytest.param({"tool.ruff.lint": ('select = ["F"]', 'fixable = ["F"]')}, "", id="rule-not-enabled"),
            pytest.param({"tool.ruff.lint": ('extend-unsafe-fixes = ["I"]',)}, MESSAGE_UNSAFE, id="unsafe"),
            pytest.param({"tool.ruff.lint": ('extend-unsafe-fixes = ["ALL"]',)}, MESSAGE_UNSAFE, id="unsafe-all"),
            pytest.param({"tool.ruff.lint": ('extend-unsafe-fixes = ["F"]',)}, "", id="unsafe-other-rule"),
            pytest.param(
                {"tool.ruff.lint": ('extend-unsafe-fixes = ["I"]', 'extend-safe-fixes = ["I"]')},
                MESSAGE_UNSAFE,
                id="unsafe-tie",
            ),
            pytest.param(
                {"tool.ruff.lint": ('extend-unsafe-fixes = ["ALL"]', 'extend-safe-fixes = ["I"]')},
                "",
                id="safe-specific",
            ),
            pytest.param({"tool.ruff": ('extend-unsafe-fixes = ["I"]',)}, MESSAGE_UNSAFE, id="unsafe-by-top-level"),
            # The same as always giving --unsafe-fixes
            pytest.param(
                {"tool.ruff": ("unsafe-fixes = true",), "tool.ruff.lint": ('extend-unsafe-fixes = ["I"]',)},
                "",
                id="unsafe-fixes-applied",
            ),
            pytest.param(
                {"tool.ruff": ("unsafe-fixes = true",), "tool.ruff.lint": ('unfixable = ["I"]',)},
                MESSAGE,
                id="unfixable-with-unsafe-fixes-applied",
            ),
            pytest.param(
                {"tool.ruff.lint": ('unfixable = ["I"]', 'extend-unsafe-fixes = ["I"]')},
                f"{MESSAGE}\n{MESSAGE_UNSAFE}",
                id="unfixable-and-unsafe",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["F"]', 'extend-unsafe-fixes = ["I"]')},
                "",
                id="unsafe-rule-not-enabled",
            ),
            pytest.param({"tool.flake8": ("max_line_length = 109",)}, "", id="ruff-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when Ruff reports unsorted imports but doesn't fix them."""
        result = RuffFixableImportSorting(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffFixableImportSorting.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
