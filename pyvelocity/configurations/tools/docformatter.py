# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements docformatter configurations.

see:
  - Welcome to docformatter! — docformatter documentation
    https://docformatter.readthedocs.io/en/latest/
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import WhereToolDefault
from pyvelocity.configurations.files.sections import docformatter
from pyvelocity.configurations.files.sections import is_not_none_value
from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class Docformatter(Tool):
    """Docformatter configurations."""

    NAME = "docformatter"
    # docformatter wraps both descriptions and summaries at this length by default when black = true.
    DEFAULT_WRAP_WITH_BLACK = 88

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        where_tool_default = WhereToolDefault(self)
        self.wrap_descriptions = ConfigurationFileParameter(
            where_tool_default,
            ConfigurationFileParameter.NAME_TOOL_DEFAULT + " wrap descriptions",
            72,
        )
        self.wrap_summaries = ConfigurationFileParameter(
            where_tool_default,
            ConfigurationFileParameter.NAME_TOOL_DEFAULT + " wrap summaries",
            79,
        )
        # docformatter is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        self.is_recursive = False
        self.is_black_compatible = False
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.docformatter)

    def overwrite(self, section_docformatter: docformatter.Docformatter | None) -> None:
        """Overwrite the defaults by the section, which also marks docformatter as used."""
        if not section_docformatter:
            return
        self.is_configured = True
        self.is_recursive = section_docformatter.is_recursive()
        self.is_black_compatible = section_docformatter.is_black_compatible()
        if self.is_black_compatible:
            self.wrap_descriptions.value = self.DEFAULT_WRAP_WITH_BLACK
            self.wrap_summaries.value = self.DEFAULT_WRAP_WITH_BLACK
        if is_not_none_value(section_docformatter.wrap_descriptions):
            self.wrap_descriptions = section_docformatter.wrap_descriptions
        if is_not_none_value(section_docformatter.wrap_summaries):
            self.wrap_summaries = section_docformatter.wrap_summaries
