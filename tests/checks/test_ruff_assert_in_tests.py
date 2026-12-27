# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-assert-in-tests check."""

import pytest

from pyvelocity.checks.ruff_assert_in_tests import RuffAssertInTests
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    'Ruff S101 reports assert in tests. Ignore it by adding "tests/*" = ["S101"] to [tool.ruff.lint.per-file-ignores]'
)


class TestRuffAssertInTests:
    """Test for RuffAssertInTests check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param(
                {"tool.ruff.lint": ('select = ["S"]',), "tool.ruff.lint.per-file-ignores": ('"tests/*" = ["S101"]',)},
                "",
                id="ignored",
            ),
            pytest.param(
                {
                    "tool.ruff.lint": ('select = ["S"]',),
                    "tool.ruff.lint.per-file-ignores": ('"**/test_*.py" = ["ALL"]',),
                },
                "",
                id="ignored-by-file-name",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["S"]',), "tool.ruff.lint.per-file-ignores": ('"!src/**" = ["S"]',)},
                "",
                id="ignored-by-negation",
            ),
            pytest.param(
                {
                    "tool.ruff.lint": ('select = ["S"]',),
                    "tool.ruff.lint.extend-per-file-ignores": ('"tests/*" = ["S101"]',),
                },
                "",
                id="ignored-by-extend",
            ),
            # Ruff compares patterns with files, not directories.
            pytest.param(
                {"tool.ruff.lint": ('select = ["S"]',), "tool.ruff.lint.per-file-ignores": ('"tests" = ["S101"]',)},
                MESSAGE,
                id="directory-ignored",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["S"]',), "tool.ruff.lint.per-file-ignores": ('"tests/*" = ["D"]',)},
                MESSAGE,
                id="another-rule-ignored",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["S"]',), "tool.ruff.lint.per-file-ignores": ('"src/*" = ["S101"]',)},
                MESSAGE,
                id="another-path-ignored",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["S"]',), "tool.ruff": ('extend-exclude = ["tests"]',)},
                "",
                id="tests-excluded",
            ),
            pytest.param({"tool.ruff.lint": ('select = ["S"]',)}, MESSAGE, id="not-ignored"),
            # Ruff doesn't enable S101 by default.
            pytest.param({"tool.ruff": ()}, "", id="default-selection"),
            pytest.param({"tool.black": ()}, "", id="ruff-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when Ruff checks assert in tests."""
        result = RuffAssertInTests(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffAssertInTests.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
