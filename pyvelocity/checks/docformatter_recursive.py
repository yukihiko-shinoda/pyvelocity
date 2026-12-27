# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about whether docformatter formats directories."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class DocformatterRecursive(Check):
    """Check that docformatter formats files in directories, instead of silently formatting nothing."""

    ID = "docformatter-recursive"

    def execute(self) -> Result:
        docformatter = self.configurations.docformatter
        if not docformatter.is_configured or docformatter.is_recursive:
            return Result(self.ID, is_ok=True, message="")
        message = (
            "docformatter silently formats nothing when a directory is given. "
            "Set recursive = true in [tool.docformatter]"
        )
        return Result(self.ID, is_ok=False, message=message)
