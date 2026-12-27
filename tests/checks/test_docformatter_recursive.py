# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for docformatter-recursive check."""

import pytest

from pyvelocity.checks.docformatter_recursive import DocformatterRecursive
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = (
    "docformatter silently formats nothing when a directory is given. Set recursive = true in [tool.docformatter]"
)


class TestDocformatterRecursive:
    """Test for DocformatterRecursive check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.docformatter": ("recursive = true",)}, "", id="recursive"),
            # docformatter accepts strings as well.
            pytest.param({"tool.docformatter": ('recursive = "True"',)}, "", id="recursive-string"),
            pytest.param({"tool.docformatter": ("recursive = false",)}, MESSAGE, id="not-recursive"),
            pytest.param({"tool.docformatter": ("wrap-summaries = 119",)}, MESSAGE, id="recursive-missing"),
            pytest.param({"tool.docformatter": ()}, MESSAGE, id="empty-section"),
            pytest.param({"tool.ruff": ("line-length = 119",)}, "", id="docformatter-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when docformatter is used without the recursive option."""
        result = DocformatterRecursive(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == DocformatterRecursive.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
