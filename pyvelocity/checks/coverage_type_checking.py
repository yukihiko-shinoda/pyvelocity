# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about coverage of blocks only for type checking."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class CoverageTypeChecking(Check):
    """Check that coverage excludes `if TYPE_CHECKING:` blocks, which never run."""

    ID = "coverage-type-checking"

    def execute(self) -> Result:
        coverage = self.configurations.coverage
        if not coverage.is_configured or coverage.excludes_type_checking:
            return Result(self.ID, is_ok=True, message="")
        message = (
            "coverage counts if TYPE_CHECKING: blocks, which never run, since exclude_lines replaces its defaults. "
            "Use exclude_also instead of exclude_lines in [tool.coverage.report]"
        )
        return Result(self.ID, is_ok=False, message=message)
