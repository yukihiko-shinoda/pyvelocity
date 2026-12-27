# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about docformatter's compatibility with Black."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class DocformatterBlack(Check):
    """Check that docformatter keeps the docstring format of Black, which Ruff's formatter follows as well."""

    ID = "docformatter-black"

    def execute(self) -> Result:
        if not self.conflicts():
            return Result(self.ID, is_ok=True, message="")
        message = "docformatter undoes the docstring format of Black and Ruff. Set black = true in [tool.docformatter]"
        return Result(self.ID, is_ok=False, message=message)

    def conflicts(self) -> bool:
        docformatter = self.configurations.docformatter
        is_applicable = docformatter.is_configured and self.configurations.uses_black_style
        return is_applicable and not docformatter.is_black_compatible
