# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for docformatter."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section


@dataclass
class Docformatter(Section):
    """Section of docformatter."""

    NAME: ClassVar[str] = "docformatter"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = [
        "wrap-descriptions",
        "wrap-summaries",
        "recursive",
        "black",
    ]
    wrap_descriptions: ConfigurationFileParameter[int | None]
    wrap_summaries: ConfigurationFileParameter[int | None]
    recursive: ConfigurationFileParameter[bool | str | None]
    black: ConfigurationFileParameter[bool | str | None]

    def is_recursive(self) -> bool:
        return self.is_true(self.recursive)

    def is_black_compatible(self) -> bool:
        return self.is_true(self.black)

    @staticmethod
    def is_true(parameter: ConfigurationFileParameter[bool | str | None]) -> bool:
        # docformatter compares options as strings ignoring case, so that it accepts "true" as well.
        return str(parameter.value).lower() == "true"
