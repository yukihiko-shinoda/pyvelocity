# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for bandit-assert-in-tests check."""

import pytest

from pyvelocity.checks.bandit_assert_in_tests import BanditAssertInTests
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = 'Bandit B101 reports assert in tests. Ignore it by setting skips = ["tests/*"] in [tool.bandit.assert_used]'


class TestBanditAssertInTests:
    """Test for BanditAssertInTests check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.bandit.assert_used": ('skips = ["tests/*"]',)}, "", id="skipped"),
            pytest.param(
                {"tool.bandit.assert_used": ('skips = ["*_test.py", "*test_*.py"]',)},
                "",
                id="skipped-by-file-name",
            ),
            # Bandit compares patterns with whole paths.
            pytest.param({"tool.bandit.assert_used": ('skips = ["test_*.py"]',)}, MESSAGE, id="skipped-only-in-root"),
            pytest.param({"tool.bandit.assert_used": ('skips = ["src/*"]',)}, MESSAGE, id="another-path-skipped"),
            pytest.param({"tool.bandit": ('exclude_dirs = ["tests"]',)}, "", id="tests-excluded"),
            pytest.param({"tool.bandit": ('skips = ["B101"]',)}, "", id="check-skipped"),
            pytest.param({"tool.bandit": ('tests = ["B102"]',)}, "", id="check-not-selected"),
            pytest.param({"tool.bandit": ()}, MESSAGE, id="not-skipped"),
            pytest.param({"tool.black": ()}, "", id="bandit-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when Bandit checks assert in tests."""
        result = BanditAssertInTests(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == BanditAssertInTests.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
