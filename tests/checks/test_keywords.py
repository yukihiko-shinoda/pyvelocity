# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for keywords check."""

import pytest

from pyvelocity.checks.keywords import Keywords
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class TestKeywords:
    """Test for Keywords check."""

    @staticmethod
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message", "expect_is_ok"),
        [
            pytest.param(
                {"project": ('keywords = ["pyvelocity"]',)},
                "",
                True,
                id="keyword-defined",
            ),
            pytest.param(
                {"project": ()},
                "keywords field is missing in [project] section of pyproject.toml",
                False,
                id="keywords-missing",
            ),
            pytest.param(
                {"project": ("keywords = []",)},
                "At least one keyword must be defined in [project] section of pyproject.toml",
                False,
                id="keywords-empty",
            ),
            pytest.param(
                {"project": ('keywords = "not-a-list"',)},
                "keywords field must be a list in [project] section of pyproject.toml",
                False,
                id="keywords-not-list",
            ),
            pytest.param(
                {"tool.ruff": ()},
                "Project section is missing in pyproject.toml",
                False,
                id="project-missing",
            ),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_keywords_check(expect_message: str, *, expect_is_ok: bool) -> None:
        """Tests keywords check scenarios."""
        configuration_files = ConfigurationFiles()
        configurations = Configurations(configuration_files)
        keywords_check = Keywords(configuration_files, configurations)
        result = keywords_check.execute()
        assert result.message == expect_message
        assert result.is_ok == expect_is_ok

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_no_pyproject_toml() -> None:
        """Tests case when no pyproject.toml exists."""
        configuration_files = ConfigurationFiles()
        configurations = Configurations(configuration_files)
        keywords_check = Keywords(configuration_files, configurations)
        result = keywords_check.execute()
        assert result.message == "pyproject.toml is required for keywords check"
        assert result.is_ok is False
