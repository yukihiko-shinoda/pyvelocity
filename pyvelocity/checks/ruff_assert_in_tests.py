# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's report of assert in tests."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class RuffAssertInTests(Check):
    """Check that Ruff doesn't report `assert` in tests, which pytest is built on."""

    ID = "ruff-assert-in-tests"

    def execute(self) -> Result:
        ruff = self.configurations.ruff
        if not ruff.is_configured or not ruff.lint.reports_assert_in_tests():
            return Result(self.ID, is_ok=True, message="")
        message = (
            "Ruff S101 reports assert in tests. "
            'Ignore it by adding "tests/*" = ["S101"] to [tool.ruff.lint.per-file-ignores]'
        )
        return Result(self.ID, is_ok=False, message=message)
