# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about mypy's strict mode."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class MypyStrict(Check):
    """Check that mypy runs in strict mode, which catches type bugs before the codebase grows."""

    ID = "mypy-strict"

    def execute(self) -> Result:
        mypy = self.configurations.mypy
        if not mypy.is_configured or mypy.is_strict:
            return Result(self.ID, is_ok=True, message="")
        message = "mypy strict mode is not enabled. Set strict = true in [tool.mypy]"
        return Result(self.ID, is_ok=False, message=message)
