# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Ruff's lint.external for Flake8 plugins."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import ClassVar

from pyvelocity.checks import Check
from pyvelocity.checks import Result
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection

if TYPE_CHECKING:
    from pyvelocity.configurations.tools.flake8 import Flake8
    from pyvelocity.configurations.tools.ruff import Ruff


@dataclass(frozen=True)
class PluginCode:
    """Rule code of a Flake8 plugin that Ruff doesn't run by default.

    Ruff reports a `# noqa` comment of such a code with RUF102 as unknown when Ruff doesn't implement the rule, or with
    RUF100 as unused when Ruff implements it only in preview, and their fixes remove the comment.
    """

    UNUSED_NOQA: ClassVar[str] = "RUF100"
    UNKNOWN_RULE_IN_NOQA: ClassVar[str] = "RUF102"

    code: str
    # Whether the rule is one of the opinionated B9 warnings of flake8-bugbear, which are opt-in.
    is_opinionated: bool
    is_preview_in_ruff: bool

    def is_used_by(self, flake8: Flake8) -> bool:
        is_selected = flake8.selects_opinionated(self.code) if self.is_opinionated else True
        return is_selected and flake8.rule_selection.is_enabled(self.code)

    def is_removed_by(self, ruff: Ruff) -> bool:
        if not self.is_preview_in_ruff:
            return ruff.rule_selection.is_enabled(self.UNKNOWN_RULE_IN_NOQA)
        # Ruff uses the comment itself once it runs the rule in preview.
        runs_rule = ruff.preview and ruff.rule_selection.is_enabled(self.code)
        return not runs_rule and ruff.rule_selection.is_enabled(self.UNUSED_NOQA)


class RuffExternal(Check):
    """Check that Ruff keeps `# noqa` comments for the rules only Flake8 plugins check.

    Ruff removes `# noqa` comments of rule codes it doesn't run, unless the codes are listed in `lint.external`.
    """

    ID = "ruff-external"
    # Which rules are in preview follows Ruff 0.17.8, so update them when Ruff stabilizes or adds any.
    PLUGIN_CODES: ClassVar[tuple[PluginCode, ...]] = (
        # flake8-bugbear
        PluginCode("B043", is_opinionated=False, is_preview_in_ruff=True),
        PluginCode("B901", is_opinionated=True, is_preview_in_ruff=True),
        PluginCode("B903", is_opinionated=True, is_preview_in_ruff=True),
        PluginCode("B909", is_opinionated=True, is_preview_in_ruff=True),
        PluginCode("B950", is_opinionated=True, is_preview_in_ruff=False),
        # dlint
        PluginCode("DUO", is_opinionated=False, is_preview_in_ruff=False),
        # Openstack/hacking
        PluginCode("H", is_opinionated=False, is_preview_in_ruff=False),
    )

    def execute(self) -> Result:
        missing = [code for code in self.list_plugin_codes() if not self.is_external(code)]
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

    def list_plugin_codes(self) -> list[str]:
        """List the codes of Flake8 plugins in use whose `# noqa` comments Ruff removes."""
        flake8 = self.configurations.flake8
        if not flake8.is_configured:
            return []
        ruff = self.configurations.ruff
        return [
            plugin.code for plugin in self.PLUGIN_CODES if plugin.is_used_by(flake8) and plugin.is_removed_by(ruff)
        ]

    def is_external(self, code: str) -> bool:
        # lint.external lists code prefixes, the same as lint.select.
        return RuleSelection.specificity(self.configurations.ruff.external, code) > RuleSelection.NOT_MATCHED
