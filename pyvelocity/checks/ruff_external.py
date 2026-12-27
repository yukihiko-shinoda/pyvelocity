# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's lint.external for Flake8 plugins."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import Check
from pyvelocity.checks import Result


class RuffExternal(Check):
    """Check that Ruff keeps `# noqa` comments for the rules only Flake8 plugins check.

    Ruff removes `# noqa` comments of rule codes it doesn't run, unless the codes are listed in `lint.external`.
    """

    ID = "ruff-external"
    # Codes of Flake8 plugins that Ruff doesn't run by default: flake8-bugbear, dlint, and Openstack/hacking.
    PLUGIN_CODES: ClassVar[tuple[str, ...]] = ("B043", "B901", "B903", "B909", "B950", "DUO", "H")

    def execute(self) -> Result:
        missing = self.list_missing_codes()
        if not missing:
            return Result(self.ID, is_ok=True, message="")
        # Joined instead of quoting each code in an f-string, which B907 in flake8-bugbear reports, or by !r, which
        # would quote with single quotes unlike the other messages.
        codes = '"' + '", "'.join(missing) + '"'
        message = (
            'Ruff removes "# noqa" comments for Flake8 plugins as unused (RUF100) or unknown (RUF102). '
            f"Keep them by adding {codes} to external in [tool.ruff.lint]"
        )
        return Result(self.ID, is_ok=False, message=message)

    def list_missing_codes(self) -> list[str]:
        """List the codes of Flake8 plugins in use whose `# noqa` comments Ruff removes, missing from `external`."""
        flake8 = self.configurations.flake8
        if not flake8.is_configured:
            return []
        lint = self.configurations.ruff.lint
        return [
            code
            for code in self.PLUGIN_CODES
            if flake8.reports(code) and lint.removes_noqa_of(code) and not lint.keeps_noqa_of(code)
        ]
