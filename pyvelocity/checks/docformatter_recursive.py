# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about whether docformatter formats directories."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class DocformatterRecursive(AdviceCheck):
    """Check that docformatter formats files in directories, instead of silently formatting nothing."""

    ID = "docformatter-recursive"

    def build_message(self) -> str:
        docformatter = self.configurations.docformatter
        if not docformatter.is_configured or docformatter.is_recursive:
            return ""
        return (
            "docformatter silently formats nothing when a directory is given. "
            "Set recursive = true in [tool.docformatter]"
        )
