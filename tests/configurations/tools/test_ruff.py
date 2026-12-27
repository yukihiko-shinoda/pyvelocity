# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff tool configuration."""

import pytest

from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.tools.ruff import Ruff


class TestRuff:
    """Test for Ruff."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        "sections_py_project_toml",
        [
            pytest.param({"tool.ruff": ("line-length = 100",)}, id="hyphen"),
            pytest.param({"tool.ruff": ("line_length = 100",)}, id="underscore"),
        ],
        indirect=True,
    )
    def test_line_length(configuration_files: ConfigurationFiles) -> None:
        """Test that the line length is read whether its key is spelled with a hyphen or an underscore."""
        expected = 100
        assert Ruff(configuration_files).line_length.value == expected
