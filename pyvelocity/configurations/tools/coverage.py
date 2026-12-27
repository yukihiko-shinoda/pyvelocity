# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements coverage configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles
    from pyvelocity.configurations.files.sections.coverage import Coverage as SectionCoverage


class Coverage(Tool):
    """Coverage configurations."""

    NAME = "coverage"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        # coverage is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        self.excludes_type_checking = True
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.coverage)

    def overwrite(self, section_coverage: SectionCoverage | None) -> None:
        if not section_coverage:
            return
        self.is_configured = True
        self.excludes_type_checking = section_coverage.excludes_type_checking()
