# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements Pylint configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import WhereToolDefault
from pyvelocity.configurations.files.sections import is_not_none_value
from pyvelocity.configurations.files.sections import pylint
from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class Format(Tool):
    """Pylint configurations."""

    NAME = "Pylint"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        self.max_line_length = ConfigurationFileParameter(
            WhereToolDefault(self),
            ConfigurationFileParameter.NAME_TOOL_DEFAULT + " max-line-length",
            100,
        )
        if configuration_files.py_project_toml and configuration_files.py_project_toml.pylint:
            self.overwrite(configuration_files.py_project_toml.pylint.format)

    def overwrite(self, pylint_format: pylint.Format | None) -> None:
        if pylint_format and is_not_none_value(pylint_format.max_line_length):
            self.max_line_length = pylint_format.max_line_length


# Reason: Aggregation of Pylint sections. pylint: disable=too-few-public-methods
class Pylint:
    """Pylint configurations, aggregating those of each section."""

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        self.format = Format(configuration_files)
        section = configuration_files.py_project_toml.pylint if configuration_files.py_project_toml else None
        # Pylint is regarded as used only when pyproject.toml has its section.
        self.is_configured = section is not None
        # Pylint ignores max-line-length when line-too-long is disabled, e.g. when B950 checks line length instead.
        self.checks_line_length = not (section and section.disables_line_too_long())
