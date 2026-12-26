# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Flake8."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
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

    def checks_e501(self) -> bool:
        """Return whether E501 of pycodestyle is enabled, which Flake8 enables unless `select` restricts it."""
        select = [RuleSelection.SELECTOR_ALL] if self._select.value is None else split_codes(self._select.value)
        select += split_codes(self._extend_select.value)
        ignore = split_codes(self._ignore.value) + split_codes(self._extend_ignore.value)
        return RuleSelection(select, ignore).is_enabled("E501")
