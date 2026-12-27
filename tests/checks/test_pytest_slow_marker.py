# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for pytest-slow-marker check."""

import pytest

from pyvelocity.checks.pytest_slow_marker import PytestSlowMarker
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    "pytest marker slow is not registered, which marks tests to skip in a fast test loop. "
    'Add "slow: marks tests as slow" to markers in [tool.pytest.ini_options]'
)


class TestPytestSlowMarker:
    """Test for PytestSlowMarker check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param(
                {"tool.pytest.ini_options": ('markers = ["slow: marks tests as slow"]',)},
                "",
                id="registered",
            ),
            pytest.param(
                {"tool.pytest.ini_options": ('markers = "slow: marks tests as slow"',)},
                "",
                id="registered-by-string",
            ),
            pytest.param(
                {"tool.pytest.ini_options": ('markers = ["slow(reason): marks tests as slow"]',)},
                "",
                id="registered-with-argument",
            ),
            pytest.param({"tool.pytest": ('markers = ["slow"]',)}, "", id="registered-without-ini-options"),
            pytest.param(
                {"tool.pytest.ini_options": ('markers = ["slowish: another marker"]',)},
                MESSAGE,
                id="another-marker",
            ),
            pytest.param({"tool.pytest.ini_options": ()}, MESSAGE, id="markers-missing"),
            pytest.param({"tool.black": ()}, "", id="pytest-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when pytest doesn't register the slow marker."""
        result = PytestSlowMarker(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == PytestSlowMarker.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
