# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Black."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import Section


@dataclass
class Black(Section):
    """Section of Black, of which pyvelocity reads no option but uses the presence."""

    NAME: ClassVar[str] = "black"
    # Options aren't checked, since pyvelocity's best practice is migrating from isort, Black, and autoflake to Ruff:
    # - https://zenn.dev/y_shinoda/articles/python-development-settings-pyproject-toml
    LIST_PARAMETER_NAME: ClassVar[list[str]] = []
