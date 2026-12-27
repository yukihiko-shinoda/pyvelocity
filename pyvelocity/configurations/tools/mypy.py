# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements mypy configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles
    from pyvelocity.configurations.files.sections.mypy import Mypy as SectionMypy


class Mypy(Tool):
    """Mypy configurations."""

    NAME = "mypy"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        # mypy is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        self.is_strict = False
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.mypy)

    def overwrite(self, section_mypy: SectionMypy | None) -> None:
        if not section_mypy:
            return
        self.is_configured = True
        self.is_strict = section_mypy.is_strict()
