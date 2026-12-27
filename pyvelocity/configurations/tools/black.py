# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements Black configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles
    from pyvelocity.configurations.files.sections.black import Black as SectionBlack


class Black(Tool):
    """Black configurations."""

    NAME = "Black"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        # Black is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.black)

    def overwrite(self, section_black: SectionBlack | None) -> None:
        if not section_black:
            return
        self.is_configured = True
