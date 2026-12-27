# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements Flake8 configurations."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import WhereToolDefault
from pyvelocity.configurations.files.sections import flake8
from pyvelocity.configurations.files.sections import is_not_none_value
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.tools import Tool

if TYPE_CHECKING:
    from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class Flake8(Tool):
    """Flake8 configurations."""

    NAME = "Flake8"
    # flake8-bugbear tells its opinionated warnings by this prefix.
    PREFIX_OPINIONATED = "B9"

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        self.max_line_length = ConfigurationFileParameter(
            WhereToolDefault(self),
            ConfigurationFileParameter.NAME_TOOL_DEFAULT + " max-line-length",
            79,
        )
        # Flake8 is regarded as used only when pyproject.toml has its section.
        self.is_configured = False
        self.explicit_select: list[str] = []
        self.rule_selection = RuleSelection(flake8.Flake8.DEFAULT_SELECT, [])
        if configuration_files.py_project_toml:
            self.overwrite(configuration_files.py_project_toml.flake8)

    def overwrite(self, section_flake8: flake8.Flake8 | None) -> None:
        """Overwrite the defaults by the section, which also marks Flake8 as used."""
        if not section_flake8:
            return
        self.is_configured = True
        if is_not_none_value(section_flake8.max_line_length):
            self.max_line_length = section_flake8.max_line_length
        self.explicit_select = section_flake8.explicit_select()
        self.rule_selection = section_flake8.rule_selection()

    def reports(self, code: str) -> bool:
        """Return whether Flake8 reports the code, which needs opting in when it is an opinionated B9 warning."""
        is_selected = self.selects_opinionated(code) if code.startswith(self.PREFIX_OPINIONATED) else True
        return is_selected and self.rule_selection.is_enabled(code)

    def selects_opinionated(self, code: str) -> bool:
        # flake8-bugbear emits its opinionated B9 warnings only when `select` or `extend_select` names a prefix of
        # their code at least 2 characters long, such as B9, unlike the other warnings, which Flake8 selects.
        return any(code[:end] in self.explicit_select for end in range(2, len(code) + 1))

    @property
    def selects_b950(self) -> bool:
        return self.selects_opinionated("B950")
