# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about H306 in hacking, which conflicts with Ruff's import sorting."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class Flake8ImportSorting(Check):
    """Check that Flake8 leaves import sorting to Ruff, whose order H306 in hacking reports."""

    ID = "flake8-import-sorting"
    # No option of Ruff's isort avoids H306, since H306 compares whole names, such as os.path, ignoring case.
    IMPORTS_NOT_ALPHABETICAL: ClassVar[str] = "H306"

    def execute(self) -> Result:
        if not self.configurations.ruff_sorts_imports_reported_by(self.IMPORTS_NOT_ALPHABETICAL):
            return Result(self.ID, is_ok=True, message="")
        message = (
            "Flake8 H306 in hacking reports imports sorted by Ruff. "
            'Disable it by adding "H306" to extend_ignore in [tool.flake8]'
        )
        return Result(self.ID, is_ok=False, message=message)
