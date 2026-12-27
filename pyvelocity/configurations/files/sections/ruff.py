# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Ruff."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.configurations.files.sections.ruff_default_rules import RUFF_DEFAULT_RULES
from pyvelocity.configurations.files.sections.rule_codes import RuleOptions
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.files.sections.rule_codes import split_codes


@dataclass
# Reason: Splitting the fields, one per option of [tool.ruff], would break SectionFactory, which fills them in the
# order of LIST_PARAMETER_NAME:
# - too-many-instance-attributes / R0902 - Pylint documentation
#   https://pylint.readthedocs.io/en/stable/user_guide/messages/refactor/too-many-instance-attributes.html
# pylint: disable-next=too-many-instance-attributes
class Ruff(Section):
    """Section of Ruff.

    Ruff reads the rule selection options from `[tool.ruff.lint]`, and still accepts their deprecated forms placed
    directly in `[tool.ruff]`.
    """

    NAME: ClassVar[str] = "ruff"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = [
        "line-length",
        "lint",
        "select",
        "extend-select",
        "ignore",
        "extend-ignore",
        "external",
        "preview",
    ]
    DEFAULT_SELECT: ClassVar[tuple[str, ...]] = RUFF_DEFAULT_RULES
    line_length: ConfigurationFileParameter[int | None]
    _lint: ConfigurationFileParameter[dict[str, Any] | None]
    _select: ConfigurationFileParameter[object]
    _extend_select: ConfigurationFileParameter[object]
    _ignore: ConfigurationFileParameter[object]
    _extend_ignore: ConfigurationFileParameter[object]
    _external: ConfigurationFileParameter[object]
    _preview: ConfigurationFileParameter[object]

    def rule_selection(self) -> RuleSelection:
        """Return the rules selected and ignored, resolved from the options as Ruff does."""
        options = RuleOptions(
            self.get_rule_option("select"),
            self.get_rule_option("extend-select"),
            self.get_rule_option("ignore"),
            self.get_rule_option("extend-ignore"),
        )
        return options.to_selection(self.DEFAULT_SELECT)

    def external(self) -> list[str]:
        """Return the rule codes unsupported by Ruff whose `# noqa` comments Ruff keeps."""
        return split_codes(self.get_rule_option("external"))

    def preview(self) -> bool:
        """Return whether Ruff runs the rules in preview, by `lint.preview` or else `preview` in `[tool.ruff]`."""
        return self.get_rule_option("preview") is True

    def get_rule_option(self, name: str) -> object:
        """Return the option in `[tool.ruff.lint]`, falling back to its deprecated form in `[tool.ruff]`."""
        lint = self._lint.value if isinstance(self._lint.value, dict) else {}
        for key in (name, name.replace("-", "_")):
            if key in lint:
                return lint[key]
        top_level = {
            "select": self._select,
            "extend-select": self._extend_select,
            "ignore": self._ignore,
            "extend-ignore": self._extend_ignore,
            "external": self._external,
            "preview": self._preview,
        }
        return top_level[name].value
