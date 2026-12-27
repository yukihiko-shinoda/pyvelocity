# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's complexity check."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class RuffComplexity(Check):
    """Check that Ruff checks the complexity of functions, which prompts splitting complex functions early.

    Ruff doesn't select C901 from mccabe by default. The check leaves `max-complexity` to the project, since the right
    value differs per project.
    """

    ID = "ruff-complexity"
    COMPLEX_STRUCTURE: ClassVar[str] = "C901"

    def execute(self) -> Result:
        ruff = self.configurations.ruff
        if not ruff.is_configured or ruff.rule_selection.is_enabled(self.COMPLEX_STRUCTURE):
            return Result(self.ID, is_ok=True, message="")
        message = (
            'Ruff C901 in mccabe is not enabled. Enable it by adding "C90" to extend-select in [tool.ruff.lint], '
            "and set max-complexity in [tool.ruff.lint.mccabe] if needed"
        )
        return Result(self.ID, is_ok=False, message=message)
