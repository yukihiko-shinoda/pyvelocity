# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Flake8."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.configurations.files.sections.rule_codes import RuleOptions
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.files.sections.rule_codes import split_codes


@dataclass
class Flake8(Section):
    """Section of flake8."""

    NAME: ClassVar[str] = "flake8"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = [
        "max-line-length",
        "select",
        "extend-select",
        "ignore",
        "extend-ignore",
    ]
    # flake8 selects error codes by prefix, and B950 stays disabled unless it is selected explicitly.
    CODES_SELECTING_B950: ClassVar[frozenset[str]] = frozenset({"B9", "B95", "B950"})
    # Flake8 selects every rule unless `select` restricts them.
    DEFAULT_SELECT: ClassVar[tuple[str, ...]] = (RuleSelection.SELECTOR_ALL,)
    _max_line_length: ConfigurationFileParameter[str | None]
    _select: ConfigurationFileParameter[str | None]
    _extend_select: ConfigurationFileParameter[str | None]
    _ignore: ConfigurationFileParameter[str | None]
    _extend_ignore: ConfigurationFileParameter[str | None]

    @property
    def max_line_length(self) -> ConfigurationFileParameter[int | None]:
        return ConfigurationFileParameter(
            self._max_line_length.where,
            self._max_line_length.name,
            None if self._max_line_length.value is None else int(self._max_line_length.value),
        )

    def selects_b950(self) -> bool:
        codes = split_codes(self._select.value) + split_codes(self._extend_select.value)
        return not self.CODES_SELECTING_B950.isdisjoint(codes)

    def rule_selection(self) -> RuleSelection:
        """Return the rules selected and ignored, resolved from the options as Flake8 does."""
        options = RuleOptions(
            self._select.value,
            self._extend_select.value,
            self._ignore.value,
            self._extend_ignore.value,
        )
        return options.to_selection(self.DEFAULT_SELECT)
