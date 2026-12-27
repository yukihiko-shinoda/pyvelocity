# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for mypy-strict check."""

import pytest

from pyvelocity.checks.mypy_strict import MypyStrict
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = "mypy strict mode is not enabled. Set strict = true in [tool.mypy]"


class TestMypyStrict:
    """Test for MypyStrict check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.mypy": ("strict = true",)}, "", id="strict"),
            pytest.param({"tool.mypy": ('strict = "true"',)}, "", id="strict-string"),
            pytest.param({"tool.mypy": ("strict = false",)}, MESSAGE, id="not-strict"),
            pytest.param({"tool.mypy": ()}, MESSAGE, id="strict-missing"),
            pytest.param({"tool.black": ()}, "", id="mypy-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when mypy doesn't run in strict mode."""
        result = MypyStrict(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == MypyStrict.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
