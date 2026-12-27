# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for docformatter-black check."""

import pytest

from pyvelocity.checks.docformatter_black import DocformatterBlack
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE = "docformatter undoes the docstring format of Black and Ruff. Set black = true in [tool.docformatter]"


class TestDocformatterBlack:
    """Test for DocformatterBlack check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param({"tool.docformatter": ("black = true",), "tool.ruff": ()}, "", id="compatible"),
            pytest.param({"tool.docformatter": ('black = "true"',), "tool.ruff": ()}, "", id="compatible-string"),
            pytest.param({"tool.docformatter": ("black = false",), "tool.ruff": ()}, MESSAGE, id="incompatible"),
            pytest.param({"tool.docformatter": (), "tool.ruff": ()}, MESSAGE, id="missing-with-ruff"),
            pytest.param({"tool.docformatter": (), "tool.black": ()}, MESSAGE, id="missing-with-black"),
            pytest.param({"tool.docformatter": ()}, "", id="formatter-not-used"),
            pytest.param({"tool.ruff": ()}, "", id="docformatter-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports when docformatter isn't compatible with the formatter in use."""
        result = DocformatterBlack(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == DocformatterBlack.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
