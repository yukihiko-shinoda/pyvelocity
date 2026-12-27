# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about docformatter's compatibility with Black."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class DocformatterBlack(AdviceCheck):
    """Check that docformatter keeps the docstring format of Black, which Ruff's formatter follows as well."""

    ID = "docformatter-black"

    def build_message(self) -> str:
        if not self.conflicts():
            return ""
        return "docformatter undoes the docstring format of Black and Ruff. Set black = true in [tool.docformatter]"

    def conflicts(self) -> bool:
        docformatter = self.configurations.docformatter
        is_applicable = docformatter.is_configured and self.configurations.uses_black_style
        return is_applicable and not docformatter.is_black_compatible
