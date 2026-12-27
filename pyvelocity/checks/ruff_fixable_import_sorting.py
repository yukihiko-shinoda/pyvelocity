# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about whether Ruff's fixes sort imports."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class RuffFixableImportSorting(AdviceCheck):
    """Check that Ruff's `--fix` sorts the imports it reports, which removes manual import reordering."""

    ID = "ruff-fixable-import-sorting"

    def build_message(self) -> str:
        ruff = self.configurations.ruff
        if not ruff.is_configured or not ruff.lint.leaves_imports_unsorted():
            return ""
        return (
            "Ruff reports unsorted imports (I001) but doesn't fix them. "
            'Include "I" in fixable, and remove it from unfixable, in [tool.ruff.lint]'
        )
