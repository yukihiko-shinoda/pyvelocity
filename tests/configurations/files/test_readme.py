# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ReadMe file configuration."""

from pathlib import Path

import pytest

from pyvelocity.configurations.files.readme import ReadMe


class TestReadMe:
    """Test for ReadMe file configuration."""

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_name_property() -> None:
        """Tests the name property returns README.md."""
        readme_path = Path("README.md")
        readme_path.write_text("# Test", encoding="utf-8")

        readme = ReadMe(readme_path)
        assert readme.name == "README.md"

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_has_badge_method() -> None:
        """Tests the generic has_badge method."""
        content = "This contains a test badge"
        readme_path = Path("README.md")
        readme_path.write_text(content, encoding="utf-8")

        readme = ReadMe(readme_path)
        assert readme.has_badge("test badge") is True
        assert readme.has_badge("missing badge") is False

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    @pytest.mark.parametrize(
        ("content", "expected"),
        [
            # Advanced setup: a CodeQL workflow in the repository.
            (
                (
                    "[![CodeQL](https://github.com/user/repo/workflows/CodeQL/badge.svg)]"
                    "(https://github.com/user/repo/actions?query=workflow%3ACodeQL)"
                ),
                True,
            ),
            # Code scanning default setup.
            (
                (
                    "[![CodeQL](https://github.com/user/repo/actions/workflows/github-code-scanning/codeql/badge.svg)]"
                    "(https://github.com/user/repo/actions/workflows/github-code-scanning/codeql)"
                ),
                True,
            ),
            # The image of the default setup with the link of the advanced setup.
            (
                (
                    "[![CodeQL](https://github.com/user/repo/actions/workflows/github-code-scanning/codeql/badge.svg)]"
                    "(https://github.com/user/repo/actions?query=workflow%3ACodeQL)"
                ),
                False,
            ),
            ("# Project without CodeQL badge", False),
        ],
    )
    def test_has_codeql_badge(content: str, *, expected: bool) -> None:
        """Tests that the CodeQL badge of either the advanced setup or the default setup is accepted."""
        readme_path = Path("README.md")
        readme_path.write_text(content, encoding="utf-8")

        assert ReadMe(readme_path).has_codeql_badge() is expected
