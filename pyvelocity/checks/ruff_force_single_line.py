# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's force-single-line for H301 in hacking."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import AdviceCheck


class RuffForceSingleLine(AdviceCheck):
    """Check that Ruff doesn't combine imports into one line, which H301 in hacking reports."""

    ID = "ruff-force-single-line"
    ONE_IMPORT_PER_LINE: ClassVar[str] = "H301"

    def build_message(self) -> str:
        # Forcing single lines while Flake8 ignores H301 isn't reported, since the tools don't conflict then.
        if self.configurations.ruff.lint.forces_single_line or not self.requires_single_line():
            return ""
        return (
            "Ruff combines imports into one line, which Flake8 H301 in hacking reports. "
            "Set force-single-line = true in [tool.ruff.lint.isort], "
            'or add "H301" to extend_ignore in [tool.flake8]'
        )

    def requires_single_line(self) -> bool:
        return self.configurations.ruff_sorts_imports_reported_by(self.ONE_IMPORT_PER_LINE)
