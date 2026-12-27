# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about pytest's marker for slow tests."""

from __future__ import annotations

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class PytestSlowMarker(Check):
    """Check that pytest registers the marker for slow tests, which enables a fast test loop that skips them."""

    ID = "pytest-slow-marker"
    SLOW = "slow"

    def execute(self) -> Result:
        pytest = self.configurations.pytest
        if not pytest.is_configured or self.SLOW in pytest.markers:
            return Result(self.ID, is_ok=True, message="")
        message = (
            "pytest marker slow is not registered, which marks tests to skip in a fast test loop. "
            'Add "slow: marks tests as slow" to markers in [tool.pytest.ini_options]'
        )
        return Result(self.ID, is_ok=False, message=message)
