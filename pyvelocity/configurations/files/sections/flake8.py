# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for Flake8."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.configurations.files.sections.rule_codes import RuleOptions
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.files.sections.rule_codes import split_codes


@dataclass
class Flake8(Section):
    """Section of flake8."""

    NAME: ClassVar[str] = "flake8"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = [
        "max-line-length",
        "select",
        "extend-select",
        "ignore",
        "extend-ignore",
    ]
    # Flake8 selects every rule unless `select` restricts them.
    DEFAULT_SELECT: ClassVar[tuple[str, ...]] = (RuleSelection.SELECTOR_ALL,)
    # Copied from IGNORE in flake8.defaults of Flake8 7.3.0. Update this when Flake8 changes it.
    DEFAULT_IGNORE: ClassVar[tuple[str, ...]] = ("E121", "E123", "E126", "E226", "E24", "E704", "W503", "W504")
    _max_line_length: ConfigurationFileParameter[str | None]
    _select: ConfigurationFileParameter[str | None]
    _extend_select: ConfigurationFileParameter[str | None]
    _ignore: ConfigurationFileParameter[str | None]
    _extend_ignore: ConfigurationFileParameter[str | None]

    @property
    def max_line_length(self) -> ConfigurationFileParameter[int | None]:
        return ConfigurationFileParameter(
            self._max_line_length.where,
            self._max_line_length.name,
            None if self._max_line_length.value is None else int(self._max_line_length.value),
        )

    def explicit_select(self) -> list[str]:
        return split_codes(self._select.value) + split_codes(self._extend_select.value)

    def rule_selection(self) -> RuleSelection:
        """Return the rules selected and ignored, resolved from the options as Flake8 does."""
        options = RuleOptions(
            self._select.value,
            self._extend_select.value,
            self.default_ignore() if self._ignore.value is None else self._ignore.value,
            self._extend_ignore.value,
        )
        return options.to_selection(self.DEFAULT_SELECT)

    def default_ignore(self) -> list[str]:
        """Return the rules Flake8 ignores without `ignore`, except those selected explicitly, even by prefix."""
        # Flake8 still ignores a rule selected by its full code when `extend-ignore` has its shorter prefix, e.g. W503
        # and W5. This regards the rule as reported, which is accepted since such settings contradict each other.
        select = self.explicit_select()
        return [
            code
            for code in self.DEFAULT_IGNORE
            if RuleSelection.specificity(select, code) == RuleSelection.NOT_MATCHED
        ]
