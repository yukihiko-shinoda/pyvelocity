# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements line length check."""

from __future__ import annotations

import math
from collections import Counter
from typing import TYPE_CHECKING
from typing import Any

from pyvelocity.checks import Check
from pyvelocity.checks import Result
from pyvelocity.configurations.files.sections import WhereToolDefault
from pyvelocity.configurations.files.sections.flake8 import Flake8 as SectionFlake8
from pyvelocity.configurations.tools.flake8 import Flake8 as ToolFlake8

if TYPE_CHECKING:
    from pyvelocity.configurations.files.sections import ConfigurationFileParameter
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
        """Builds message."""
        parameters = (param for param in self.parameters if param.value != self.most_common[0])
        messages = [param.message for param in parameters]
        return f"Line length are not consistent.\n\tMost common = {self.most_common[0]}\n\t" + "\n\t".join(messages)


class PylintLineTooLong:
    """Advice to leave the line length check to B950 in flake8-bugbear instead of Pylint's line-too-long.

    Checking line length in Pylint as well duplicates the work of B950, and max-line-length is unused once line-too-
    long is disabled.
    """

    def __init__(self, pylint: Pylint) -> None:
        self.pylint = pylint

    def build_message(self) -> str:
        """Build the advice, or an empty string when Pylint's settings follow it."""
        max_line_length = self.pylint.format.max_line_length
        if self.pylint.checks_line_length:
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


class Flake8BugbearB950:
    """Requirement to check line length with B950 in flake8-bugbear, which this check is built on."""

    def __init__(self, flake8: ToolFlake8) -> None:
        self.flake8 = flake8

    def build_message(self) -> str:
        if self.flake8.selects_b950:
            return ""
        return 'B950 in flake8-bugbear is not enabled. Enable it by adding "B9" to extend_select in [tool.flake8]'


class LineLength(Check):
    """Check about line length."""

    ID = "line-length"

    def execute(self) -> Result:
        messages = [
            self.check_consistency(),
            Flake8BugbearB950(self.configurations.flake8).build_message(),
            PylintLineTooLong(self.configurations.pylint).build_message(),
        ]
        message = "\n".join(message for message in messages if message)
        return Result(self.ID, not message, message)

    def check_consistency(self) -> str:
        """Return the error message when line length settings are not consistent, otherwise an empty string."""
        target_parameters: list[ConfigurationFileParameter[int]] = [
            self.configurations.docformatter.wrap_descriptions,
            self.configurations.docformatter.wrap_summaries,
            self.configurations.flake8.max_line_length,
            *self.list_pylint_parameters(),
            self.configurations.ruff.line_length,
        ]
        parameters = [ParameterFactory.create(parameter) for parameter in target_parameters]
        counter = Counter(parameter.value for parameter in parameters)
        most_common = counter.most_common()[0]
        is_ok = most_common[1] == len(target_parameters)
        return "" if is_ok else Error(most_common, parameters).build_message()

    def list_pylint_parameters(self) -> list[ConfigurationFileParameter[int]]:
        pylint = self.configurations.pylint
        return [pylint.format.max_line_length] if pylint.checks_line_length else []
