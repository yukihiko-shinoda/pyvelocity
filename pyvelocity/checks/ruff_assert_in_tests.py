# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's report of assert in tests."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class RuffAssertInTests(AdviceCheck):
    """Check that Ruff doesn't report `assert` in tests, which pytest is built on."""

    ID = "ruff-assert-in-tests"

    def build_message(self) -> str:
        ruff = self.configurations.ruff
        if not ruff.is_configured or not ruff.lint.reports_assert_in_tests():
            return ""
        return (
            "Ruff S101 reports assert in tests. "
            'Ignore it by adding "tests/*" = ["S101"] to [tool.ruff.lint.per-file-ignores]'
        )
