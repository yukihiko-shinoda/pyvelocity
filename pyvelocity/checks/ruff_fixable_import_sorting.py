# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about whether Ruff's fixes sort imports."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class RuffFixableImportSorting(Check):
    """Check that Ruff's `--fix` sorts the imports it reports, which removes manual import reordering."""

    ID = "ruff-fixable-import-sorting"

    def execute(self) -> Result:
        ruff = self.configurations.ruff
        if not ruff.is_configured or not ruff.lint.leaves_imports_unsorted():
            return Result(self.ID, is_ok=True, message="")
        message = (
            "Ruff reports unsorted imports (I001) but doesn't fix them. "
            'Include "I" in fixable, and remove it from unfixable, in [tool.ruff.lint]'
        )
        return Result(self.ID, is_ok=False, message=message)
