# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements Ruff configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import WhereToolDefault
from pyvelocity.configurations.files.sections import is_not_none_value
from pyvelocity.configurations.files.sections.ruff import RuffLint
from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles
    from pyvelocity.configurations.files.sections.ruff import Ruff as SectionRuff


class Ruff(Tool):
    """Ruff configurations."""

    NAME = "Ruff"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        self.line_length = ConfigurationFileParameter(
            WhereToolDefault(self),
            ConfigurationFileParameter.NAME_TOOL_DEFAULT + " line-length",
            88,
        )
        # Ruff is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        # The linter options of an empty table are Ruff's defaults.
        self.lint = RuffLint({})
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.ruff)

    def overwrite(self, section_ruff: SectionRuff | None) -> None:
        if not section_ruff:
            return
        self.is_configured = True
        if is_not_none_value(section_ruff.top_level.line_length):
            self.line_length = section_ruff.top_level.line_length
        self.lint = section_ruff.lint
