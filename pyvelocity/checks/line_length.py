# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements line length check."""

from __future__ import annotations

import math
from collections import Counter
from typing import TYPE_CHECKING
from typing import Any

from pyvelocity.checks import AdviceCheck
from pyvelocity.configurations.files.sections import WhereToolDefault
from pyvelocity.configurations.files.sections.flake8 import Flake8 as SectionFlake8
from pyvelocity.configurations.tools.flake8 import Flake8 as ToolFlake8

if TYPE_CHECKING:
    from pyvelocity.configurations.files.sections import ConfigurationFileParameter
    from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
    from pyvelocity.configurations.tools.pylint import Pylint


class Parameter:
    """Configuration parameter wrapper."""

    def __init__(self, parameter: ConfigurationFileParameter[int]) -> None:
        self.parameter = parameter

    @property
    def value(self) -> int:
        return self.parameter.value

    @property
    def message(self) -> str:
        return f"{self.parameter.full_name} = {self.parameter.value!s}"


class Flake8Parameter(Parameter):
    """Flake8 specific parameter with B950 calculation."""

    @property
    def value(self) -> int:
        return self.calculate_bugbear_b950_max_allowed()

    def calculate_bugbear_b950_max_allowed(self) -> int:
        # B950 reports a line when `length > max_line_length * 1.1`, so the longest allowed line is the floor of
        # that product, not its rounded value. Computing the same float product as flake8-bugbear keeps the
        # result identical to its check, floating-point error included.
        return math.floor(self.parameter.value * 1.1)

    @property
    def message(self) -> str:
        return super().message + f" (B950 in flake8-bugbear allows up to: {self.value!s})"


class ParameterFactory:
    """Factory for creating parameter instances."""

    @classmethod
    def create(cls, configuration: ConfigurationFileParameter[int]) -> Parameter:
        if cls.is_flake8(configuration):
            return Flake8Parameter(configuration)
        return Parameter(configuration)

    @staticmethod
    def is_flake8(configuration: ConfigurationFileParameter[int]) -> bool:
        where_string = str(configuration.where)
        return SectionFlake8.NAME in where_string or ToolFlake8.NAME in where_string


class Error:
    """Line length consistency error."""

    def __init__(
        self,
        most_common: tuple[Any | None, int],
        parameters: list[Parameter],
    ) -> None:
        self.most_common = most_common
        self.parameters = parameters

    def build_message(self) -> str:
        """Build message."""
        parameters = (param for param in self.parameters if param.value != self.most_common[0])
        messages = [param.message for param in parameters]
        return f"Line length are not consistent.\n\tMost common = {self.most_common[0]}\n\t" + "\n\t".join(messages)


class PylintLineTooLong:
    """Advice to leave the line length check to B950 in flake8-bugbear instead of Pylint's line-too-long.

    Checking line length in Pylint as well duplicates the work of B950, and max-line-length is unused once line-too-
    long is disabled.
    """

    def __init__(self, pylint: Pylint, *, uses_flake8: bool) -> None:
        self.pylint = pylint
        self.uses_flake8 = uses_flake8

    def build_message(self) -> str:
        """Build the advice, or an empty string when Pylint's settings follow it or Pylint isn't used."""
        max_line_length = self.pylint.format.max_line_length
        if self.pylint.checks_line_length:
            # Without Flake8, B950 can't check line length instead of Pylint.
            if not (self.pylint.is_configured and self.uses_flake8):
                return ""
            return (
                "Pylint line-too-long is enabled although B950 in flake8-bugbear checks line length. "
                'Disable it by adding "line-too-long" to disable in [tool.pylint]'
            )
        if not isinstance(max_line_length.where, WhereToolDefault):
            return (
                f"{max_line_length.full_name} = {max_line_length.value!s} is unused "
                "since Pylint line-too-long is disabled. Remove it"
            )
        return ""


class PycodestyleE501:
    """Advice to leave the line length check to B950 in flake8-bugbear instead of E501 in Ruff or Flake8.

    E501 reports every line longer than the line length, so it duplicates the work of B950 and also defeats the 10%
    tolerance B950 gives.
    """

    CODE = "E501"

    def __init__(self, tool_name: str, where_to_ignore: str, rule_selection: RuleSelection) -> None:
        self.tool_name = tool_name
        self.where_to_ignore = where_to_ignore
        self.rule_selection = rule_selection

    def build_message(self) -> str:
        """Build the advice, or an empty string when the tool doesn't check E501."""
        if not self.rule_selection.is_enabled(self.CODE):
            return ""
        return (
            f"{self.tool_name} E501 is enabled although B950 in flake8-bugbear checks line length. "
            f'Disable it by adding "E501" to {self.where_to_ignore}'
        )


class Flake8BugbearB950:
    """Requirement to check line length with B950 in flake8-bugbear, which this check is built on."""

    def __init__(self, flake8: ToolFlake8) -> None:
        self.flake8 = flake8

    def build_message(self) -> str:
        if self.flake8.selects_b950:
            return ""
        return 'B950 in flake8-bugbear is not enabled. Enable it by adding "B9" to extend_select in [tool.flake8]'


class LineLength(AdviceCheck):
    """Check that the tools in use agree on line length, and that only one of them checks it.

    A tool is regarded as used only when pyproject.toml has its section.
    """

    ID = "line-length"

    def build_message(self) -> str:
        messages = [self.check_consistency(), *self.list_advices()]
        return "\n".join(message for message in messages if message)

    def list_advices(self) -> list[str]:
        """List the advices to leave the line length check to B950, which need Flake8 except Pylint's unused option."""
        ruff = self.configurations.ruff
        flake8 = self.configurations.flake8
        pylint = PylintLineTooLong(self.configurations.pylint, uses_flake8=flake8.is_configured).build_message()
        if not flake8.is_configured:
            return [pylint]
        return [
            Flake8BugbearB950(flake8).build_message(),
            pylint,
            PycodestyleE501(ruff.NAME, "ignore in [tool.ruff.lint]", ruff.lint.rule_selection).build_message(),
            PycodestyleE501(flake8.NAME, "extend_ignore in [tool.flake8]", flake8.rule_selection).build_message(),
        ]

    def check_consistency(self) -> str:
        """Return the error message when line length settings are not consistent, otherwise an empty string."""
        parameters = [ParameterFactory.create(parameter) for parameter in self.list_parameters()]
        if not parameters:
            return ""
        most_common = Counter(parameter.value for parameter in parameters).most_common()[0]
        is_ok = most_common[1] == len(parameters)
        return "" if is_ok else Error(most_common, parameters).build_message()

    def list_parameters(self) -> list[ConfigurationFileParameter[int]]:
        """List the line length settings of the tools in use."""
        docformatter = self.configurations.docformatter
        flake8 = self.configurations.flake8
        pylint = self.configurations.pylint
        ruff = self.configurations.ruff
        settings = [
            (docformatter.is_configured, docformatter.wrap_descriptions),
            (docformatter.is_configured, docformatter.wrap_summaries),
            (flake8.is_configured, flake8.max_line_length),
            (pylint.is_configured and pylint.checks_line_length, pylint.format.max_line_length),
            (ruff.is_configured, ruff.line_length),
        ]
        return [parameter for is_used, parameter in settings if is_used]
