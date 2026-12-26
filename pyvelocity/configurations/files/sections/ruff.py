# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Ruff."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.files.sections.rule_codes import split_codes


@dataclass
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
    ]
    # Ruff's default selection, which doesn't include E501.
    DEFAULT_SELECT: ClassVar[tuple[str, ...]] = ("E4", "E7", "E9", "F")
    line_length: ConfigurationFileParameter[int | None]
    _lint: ConfigurationFileParameter[dict[str, Any] | None]
    _select: ConfigurationFileParameter[object]
    _extend_select: ConfigurationFileParameter[object]
    _ignore: ConfigurationFileParameter[object]
    _extend_ignore: ConfigurationFileParameter[object]

    def checks_e501(self) -> bool:
        """Return whether E501 of pycodestyle is enabled."""
        select_value = self.get_rule_option("select")
        select = list(self.DEFAULT_SELECT) if select_value is None else split_codes(select_value)
        select += split_codes(self.get_rule_option("extend-select"))
        ignore = split_codes(self.get_rule_option("ignore")) + split_codes(self.get_rule_option("extend-ignore"))
        return RuleSelection(select, ignore).is_enabled("E501")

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
        }
        return top_level[name].value
