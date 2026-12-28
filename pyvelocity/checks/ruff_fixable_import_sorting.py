# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about whether Ruff's fixes sort imports."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import AdviceCheck


class RuffFixableImportSorting(AdviceCheck):
    """Check that Ruff's `--fix` sorts the imports it reports, which removes manual import reordering."""

    ID = "ruff-fixable-import-sorting"
    MESSAGE_NOT_FIXABLE: ClassVar[str] = (
        "Ruff reports unsorted imports (I001) but doesn't fix them. "
        'Include "I" in fixable, and remove it from unfixable, in [tool.ruff.lint]'
    )
    MESSAGE_UNSAFE: ClassVar[str] = (
        "Ruff reports unsorted imports (I001) but fixes them only with --unsafe-fixes. "
        'Remove "I" from extend-unsafe-fixes, or add "I" to extend-safe-fixes when extend-unsafe-fixes has "ALL", '
        "in [tool.ruff.lint]"
    )

    def build_message(self) -> str:
        ruff = self.configurations.ruff
        if not ruff.is_configured:
            return ""
        messages = []
        if ruff.lint.leaves_imports_unsorted():
            messages.append(self.MESSAGE_NOT_FIXABLE)
        if ruff.lint.sorts_imports_only_by_unsafe_fixes():
            messages.append(self.MESSAGE_UNSAFE)
        return "\n".join(messages)
