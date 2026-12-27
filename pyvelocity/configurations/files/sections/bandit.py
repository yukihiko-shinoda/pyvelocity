# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Bandit."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.configurations.files.sections.path_patterns import PathPattern


@dataclass
class Bandit(Section):
    """Section of Bandit."""

    NAME: ClassVar[str] = "bandit"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["assert_used", "exclude_dirs", "skips", "tests"]
    ASSERT_USED: ClassVar[str] = "B101"
    assert_used: ConfigurationFileParameter[dict[str, Any] | None]
    exclude_dirs: ConfigurationFileParameter[list[str] | None]
    skips: ConfigurationFileParameter[list[str] | None]
    tests: ConfigurationFileParameter[list[str] | None]

    def reports_assert_in_tests(self) -> bool:
        """Return whether Bandit reports `assert` in test files."""
        return self.runs_assert_used() and not self.skips_test_files()

    def runs_assert_used(self) -> bool:
        # `tests` lists the checks to run, not test files. Bandit runs every check when it isn't set.
        tests = self.tests.value or [self.ASSERT_USED]
        return self.ASSERT_USED in tests and self.ASSERT_USED not in (self.skips.value or [])

    def skips_test_files(self) -> bool:
        """Return whether Bandit skips `assert` in test files, or excludes the files."""
        skips = (self.assert_used.value or {}).get("skips", [])
        if any(PathPattern(skip).matches_test_file_paths() for skip in skips):
            return True
        return any(PathPattern(directory).names_tests for directory in self.exclude_dirs.value or [])
