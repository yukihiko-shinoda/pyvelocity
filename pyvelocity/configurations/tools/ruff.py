# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements Ruff configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import WhereToolDefault
from pyvelocity.configurations.files.sections import is_not_none_value
from pyvelocity.configurations.files.sections import ruff
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles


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
        self.rule_selection = RuleSelection(ruff.Ruff.DEFAULT_SELECT, [])
        self.external: list[str] = []
        self.preview = False
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.ruff)

    def overwrite(self, section_ruff: ruff.Ruff | None) -> None:
        """Overwrite the defaults by the section."""
        if not section_ruff:
            return
        self.is_configured = True
        if is_not_none_value(section_ruff.line_length):
            self.line_length = section_ruff.line_length
        self.rule_selection = section_ruff.rule_selection()
        self.external = section_ruff.external()
        self.preview = section_ruff.preview()
