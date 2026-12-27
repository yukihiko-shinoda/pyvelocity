# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about mypy's strict mode."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class MypyStrict(AdviceCheck):
    """Check that mypy runs in strict mode, which catches type bugs before the codebase grows."""

    ID = "mypy-strict"

    def build_message(self) -> str:
        mypy = self.configurations.mypy
        if not mypy.is_configured or mypy.is_strict:
            return ""
        return "mypy strict mode is not enabled. Set strict = true in [tool.mypy]"
