# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about coverage of blocks only for type checking."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class CoverageTypeChecking(AdviceCheck):
    """Check that coverage excludes `if TYPE_CHECKING:` blocks, which never run."""

    ID = "coverage-type-checking"

    def build_message(self) -> str:
        coverage = self.configurations.coverage
        if not coverage.is_configured or coverage.excludes_type_checking:
            return ""
        return (
            "coverage counts if TYPE_CHECKING: blocks, which never run, since exclude_lines replaces its defaults. "
            "Use exclude_also instead of exclude_lines in [tool.coverage.report]"
        )
