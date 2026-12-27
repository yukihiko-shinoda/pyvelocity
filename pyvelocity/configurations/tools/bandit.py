# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements Bandit configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles
    from pyvelocity.configurations.files.sections.bandit import Bandit as SectionBandit


class Bandit(Tool):
    """Bandit configurations."""

    NAME = "Bandit"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        # Bandit is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        self.reports_assert_in_tests = False
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.bandit)

    def overwrite(self, section_bandit: SectionBandit | None) -> None:
        if not section_bandit:
            return
        self.is_configured = True
        self.reports_assert_in_tests = section_bandit.reports_assert_in_tests()
