# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's pydocstyle convention."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class RuffPydocstyleConvention(AdviceCheck):
    """Check that Ruff checks docstrings by a convention, which keeps docstring style uniform.

    Without a convention, Ruff runs pydocstyle rules of different docstring styles together. The check leaves which
    convention to use to the project.
    """

    ID = "ruff-pydocstyle-convention"

    def build_message(self) -> str:
        ruff = self.configurations.ruff
        if not ruff.is_configured or not ruff.lint.lacks_convention():
            return ""
        return (
            "Ruff pydocstyle checks docstrings without a convention. "
            'Set convention in [tool.ruff.lint.pydocstyle], e.g. convention = "google"'
        )
