# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for mypy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section


@dataclass
class Mypy(Section):
    """Section of mypy."""

    NAME: ClassVar[str] = "mypy"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["strict"]
    strict: ConfigurationFileParameter[bool | str | None]

    def is_strict(self) -> bool:
        # mypy accepts strings as well.
        return str(self.strict.value).lower() in {"true", "yes", "on", "1"}
