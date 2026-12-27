# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for coverage-type-checking check."""

import pytest

from pyvelocity.checks.coverage_type_checking import CoverageTypeChecking
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    "coverage counts if TYPE_CHECKING: blocks, which never run, since exclude_lines replaces its defaults. "
    "Use exclude_also instead of exclude_lines in [tool.coverage.report]"
)


class TestCoverageTypeChecking:
    """Test for CoverageTypeChecking check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            # coverage excludes the blocks by default.
            pytest.param({"tool.coverage.report": ()}, "", id="default"),
            pytest.param(
                {"tool.coverage.report": ('exclude_also = ["raise NotImplementedError"]',)},
                "",
                id="default-extended",
            ),
            pytest.param(
                {"tool.coverage.report": ('exclude_lines = ["pragma: no cover"]',)},
                MESSAGE,
                id="default-replaced",
            ),
            pytest.param(
                {"tool.coverage.report": ('exclude_lines = ["if TYPE_CHECKING:"]',)},
                "",
                id="in-exclude-lines",
            ),
            pytest.param(
                {
                    "tool.coverage.report": (
                        'exclude_lines = ["pragma: no cover"]',
                        'exclude_also = ["if .*TYPE_CHECKING:"]',
                    ),
                },
                "",
                id="in-exclude-also",
            ),
            pytest.param({"tool.coverage.run": ("branch = true",)}, "", id="report-missing"),
            pytest.param({"tool.black": ()}, "", id="coverage-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when coverage counts blocks only for type checking."""
        result = CoverageTypeChecking(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == CoverageTypeChecking.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
