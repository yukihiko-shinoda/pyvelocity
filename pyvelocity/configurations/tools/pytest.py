# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements pytest configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles
    from pyvelocity.configurations.files.sections.pytest import Pytest as SectionPytest


class Pytest(Tool):
    """Pytest configurations."""

    NAME = "pytest"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        # pytest is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        self.markers: list[str] = []
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.pytest)

    def overwrite(self, section_pytest: SectionPytest | None) -> None:
        if not section_pytest:
            return
        self.is_configured = True
        self.markers = section_pytest.list_markers()
