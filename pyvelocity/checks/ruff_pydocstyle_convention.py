# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's pydocstyle convention."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class RuffPydocstyleConvention(Check):
    """Check that Ruff checks docstrings by a convention, which keeps docstring style uniform.

    Without a convention, Ruff runs pydocstyle rules of different docstring styles together. The check leaves which
    convention to use to the project.
    """

    ID = "ruff-pydocstyle-convention"

    def execute(self) -> Result:
        ruff = self.configurations.ruff
        if not ruff.is_configured or not ruff.lint.lacks_convention():
            return Result(self.ID, is_ok=True, message="")
        message = (
            "Ruff pydocstyle checks docstrings without a convention. "
            'Set convention in [tool.ruff.lint.pydocstyle], e.g. convention = "google"'
        )
        return Result(self.ID, is_ok=False, message=message)
