# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements judgement of whether path patterns in settings of linters match test files."""

from __future__ import annotations

from fnmatch import fnmatch
from typing import ClassVar


class PathPattern:
    """Path pattern in settings of a linter.

    pyvelocity doesn't look for test files, but regards a pattern containing "test" as the one about them, so that it
    accepts any layout, such as `tests/*`, `**/test_*.py`, and `*_test.py`.
    """

    EXAMPLE_TEST_FILE: ClassVar[str] = "tests/test_example.py"

    def __init__(self, pattern: object) -> None:
        self.pattern = str(pattern)

    @property
    def names_tests(self) -> bool:
        return "test" in self.pattern.lower()

    def matches_test_files(self) -> bool:
        """Return whether the pattern matches test files, not only their directory as `tests` does."""
        # Ruff applies a pattern starting with an exclamation mark to the files that don't match the rest.
        if self.pattern.startswith("!"):
            return not self.names_tests
        is_file_pattern = "*" in self.pattern or self.pattern.endswith(".py")
        return (self.names_tests and is_file_pattern) or fnmatch(self.EXAMPLE_TEST_FILE, self.pattern)

    def matches_test_file_paths(self) -> bool:
        """Return whether the pattern matches test files when compared with their paths, not with their names."""
        is_path_pattern = "/" in self.pattern or self.pattern.startswith("*")
        return is_path_pattern and self.matches_test_files()
