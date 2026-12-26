# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's lint.external for Flake8 plugins."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import Check
from pyvelocity.checks import Result
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection


class RuffExternal(Check):
    """Check that Ruff keeps `# noqa` comments for the rules only Flake8 plugins check.

    RUF100 in Ruff reports `# noqa` comments of rule codes Ruff doesn't support as unused, and its fix removes them,
    unless the codes are listed in `lint.external`.
    """

    ID = "ruff-external"
    UNUSED_NOQA: ClassVar[str] = "RUF100"
    # B950 in flake8-bugbear, Openstack/hacking, and dlint, none of which Ruff implements.
    CODE_B950: ClassVar[str] = "B950"
    PLUGIN_CODES_ENABLED_BY_DEFAULT: ClassVar[tuple[str, ...]] = ("H", "DUO")

    def execute(self) -> Result:
        missing = [code for code in self.list_plugin_codes() if not self.is_external(code)]
        if not missing:
            return Result(self.ID, is_ok=True, message="")
        # Joined instead of quoting each code in an f-string, which B907 in flake8-bugbear reports, or by !r, which
        # would quote with single quotes unlike the other messages.
        codes = '"' + '", "'.join(missing) + '"'
        message = (
            'Ruff RUF100 removes "# noqa" comments for Flake8 plugins as unused. '
            f"Keep them by adding {codes} to external in [tool.ruff.lint]"
        )
        return Result(self.ID, is_ok=False, message=message)

    def list_plugin_codes(self) -> list[str]:
        """List the codes of Flake8 plugins in use, or nothing when RUF100 can't remove their `# noqa` comments."""
        flake8 = self.configurations.flake8
        if not flake8.is_configured or not self.configurations.ruff.rule_selection.is_enabled(self.UNUSED_NOQA):
            return []
        # B9 in flake8-bugbear is opt-in, while the other plugins check every installed project by default.
        codes = [self.CODE_B950] if flake8.selects_b950 else []
        codes += self.PLUGIN_CODES_ENABLED_BY_DEFAULT
        return [code for code in codes if flake8.rule_selection.is_enabled(code)]

    def is_external(self, code: str) -> bool:
        # lint.external lists code prefixes, the same as lint.select.
        return RuleSelection.specificity(self.configurations.ruff.external, code) > RuleSelection.NOT_MATCHED
