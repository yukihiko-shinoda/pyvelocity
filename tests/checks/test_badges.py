# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for badges check."""

from pathlib import Path

import pytest

from pyvelocity.checks.badges import Badges
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

# Each badge is split into its alt text, image URL, and link URL to fit the line length.
# fmt: off  # Reason: For readability.
_README_PYVELOCITY = (
    "\n"
    "            # Project\n"
    "            [![Test]"
    "(https://github.com/user/repo/workflows/Test/badge.svg)]"
    "(https://github.com/user/repo/actions?query=workflow%3ATest)\n"
    "            [![CodeQL]"
    "(https://github.com/user/repo/workflows/CodeQL/badge.svg)]"
    "(https://github.com/user/repo/actions?query=workflow%3ACodeQL)\n"
    "            [![Code Coverage]"
    "(https://qlty.sh/gh/user/projects/project123/coverage.svg)]"
    "(https://qlty.sh/gh/user/projects/project123)\n"
    "            [![Maintainability]"
    "(https://qlty.sh/gh/user/projects/project123/maintainability.svg)]"
    "(https://qlty.sh/gh/user/projects/project123)\n"
    "            [![Dependabot]"
    "(https://flat.badgen.net/github/dependabot/user/repo?icon=dependabot)]"
    "(https://github.com/user/repo/security/dependabot)\n"
    "            [![Python versions]"
    "(https://img.shields.io/pypi/pyversions/package.svg)]"
    "(https://pypi.org/project/package/)\n"
    "            [![X URL]"
    "(https://img.shields.io/twitter/url?style=social&url=https%3A%2F%2Fgithub.com%2Fuser%2Frepo)]"
    "(https://x.com/intent/post?text=Check%20out%20this%20project"
    "&url=https%3A%2F%2Fpypi.org%2Fproject%2Fpackage%2F&hashtags=python)\n"
    "            "
)
_README_GOD_SLAYER = (
    "\n"
    "            [![Test]"
    "(https://github.com/yukihiko-shinoda/god-slayer/workflows/Test/badge.svg)]"
    "(https://github.com/yukihiko-shinoda/god-slayer/actions?query=workflow%3ATest)\n"
    "            [![CodeQL]"
    "(https://github.com/yukihiko-shinoda/god-slayer/workflows/CodeQL/badge.svg)]"
    "(https://github.com/yukihiko-shinoda/god-slayer/actions?query=workflow%3ACodeQL)\n"
    "            [![Code Coverage]"
    "(https://qlty.sh/gh/yukihiko-shinoda/projects/god-slayer/coverage.svg)]"
    "(https://qlty.sh/gh/yukihiko-shinoda/projects/god-slayer)\n"
    "            [![Maintainability]"
    "(https://qlty.sh/gh/yukihiko-shinoda/projects/god-slayer/maintainability.svg)]"
    "(https://qlty.sh/gh/yukihiko-shinoda/projects/god-slayer)\n"
    "            [![Dependabot]"
    "(https://flat.badgen.net/github/dependabot/yukihiko-shinoda/god-slayer?icon=dependabot)]"
    "(https://github.com/yukihiko-shinoda/god-slayer/security/dependabot)\n"
    "            [![Python versions]"
    "(https://img.shields.io/pypi/pyversions/godslayer.svg)]"
    "(https://pypi.org/project/godslayer)\n"
    "            [![X URL]"
    "(https://img.shields.io/twitter/url?style=social&url=https%3A%2F%2Fgithub.com%2Fyukihiko-shinoda%2Fgod-slayer)]"
    "(https://x.com/intent/post?text=God%20Slayer"
    "&url=https%3A%2F%2Fpypi.org%2Fproject%2Fgodslayer%2F&hashtags=python)\n"
    "            "
)
# The CodeQL badge for the code scanning default setup, which has no CodeQL workflow in the repository.
_README_CODEQL_DEFAULT_SETUP = _README_PYVELOCITY.replace(
    "(https://github.com/user/repo/workflows/CodeQL/badge.svg)]"
    "(https://github.com/user/repo/actions?query=workflow%3ACodeQL)",
    "(https://github.com/user/repo/actions/workflows/github-code-scanning/codeql/badge.svg)]"
    "(https://github.com/user/repo/actions/workflows/github-code-scanning/codeql)",
)
# fmt: on


class TestBadges:
    """Test for Badges check."""

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_no_readme_file() -> None:
        """Tests case when README.md doesn't exist."""
        configuration_files = ConfigurationFiles()
        configurations = Configurations(configuration_files)
        badges_check = Badges(configuration_files, configurations)
        result = badges_check.execute()
        assert result.message == "README.md file not found"
        assert result.is_ok is False

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    @pytest.mark.parametrize("readme_content", [_README_PYVELOCITY, _README_GOD_SLAYER, _README_CODEQL_DEFAULT_SETUP])
    def test_all_badges_present(readme_content: str) -> None:
        """Tests case when all badges are present in README.md."""
        Path("README.md").write_text(readme_content, encoding="utf-8")

        configuration_files = ConfigurationFiles()
        configurations = Configurations(configuration_files)
        badges_check = Badges(configuration_files, configurations)
        result = badges_check.execute()
        assert result.message == ""
        assert result.is_ok is True

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_missing_badges() -> None:
        """Tests case when some badges are missing from README.md."""
        readme_content = """
        # Project
        [![Test](https://github.com/user/repo/workflows/Test/badge.svg)](https://github.com/user/repo/actions?query=workflow%3ATest)
        """
        Path("README.md").write_text(readme_content, encoding="utf-8")

        configuration_files = ConfigurationFiles()
        configurations = Configurations(configuration_files)
        badges_check = Badges(configuration_files, configurations)
        result = badges_check.execute()

        assert result.is_ok is False
        assert "README.md is missing the following badges:" in result.message
        assert "CodeQL badge" in result.message
        assert "Code Coverage badge" in result.message
