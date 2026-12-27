# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Bandit's report of assert in tests."""

from __future__ import annotations

from pyvelocity.checks import AdviceCheck


class BanditAssertInTests(AdviceCheck):
    """Check that Bandit doesn't report `assert` in tests, which pytest is built on."""

    ID = "bandit-assert-in-tests"

    def build_message(self) -> str:
        bandit = self.configurations.bandit
        if not bandit.is_configured or not bandit.reports_assert_in_tests:
            return ""
        return (
            "Bandit B101 reports assert in tests. "
            'Ignore it by setting skips = ["tests/*"] in [tool.bandit.assert_used]'
        )
