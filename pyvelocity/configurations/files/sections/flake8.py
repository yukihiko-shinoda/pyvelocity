# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Flake8."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section


@dataclass
class Flake8(Section):
    """Section of flake8."""

    NAME: ClassVar[str] = "flake8"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["max-line-length", "select", "extend-select"]
    # flake8 selects error codes by prefix, and B950 stays disabled unless it is selected explicitly.
    CODES_SELECTING_B950: ClassVar[frozenset[str]] = frozenset({"B9", "B95", "B950"})
    _max_line_length: ConfigurationFileParameter[str | None]
    _select: ConfigurationFileParameter[str | None]
    _extend_select: ConfigurationFileParameter[str | None]

    @property
    def max_line_length(self) -> ConfigurationFileParameter[int | None]:
        return ConfigurationFileParameter(
            self._max_line_length.where,
            self._max_line_length.name,
            None if self._max_line_length.value is None else int(self._max_line_length.value),
        )

    def selects_b950(self) -> bool:
        codes = self.split(self._select.value) + self.split(self._extend_select.value)
        return not self.CODES_SELECTING_B950.isdisjoint(codes)

    @staticmethod
    def split(value: object) -> list[str]:
        """Split a list or a comma-separated string of error codes into uppercase codes."""
        if value is None:
            return []
        items = value if isinstance(value, list) else str(value).split(",")
        return [str(item).strip().upper() for item in items]
