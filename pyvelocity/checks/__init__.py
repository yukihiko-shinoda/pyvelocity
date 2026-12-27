# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements checks."""

from abc import ABC
from abc import abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles


@dataclass
class Result:
    # Reason: No problem. pylint: disable=invalid-name
    id: str
    is_ok: bool
    message: str


class Check(ABC):
    """Abstract check class."""

    ID: ClassVar[str]

    def __init__(self, configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        self.configuration_files = configuration_files
        self.configurations = configurations

    @abstractmethod
    def execute(self) -> Result:
        raise NotImplementedError  # pragma: no cover


class AdviceCheck(Check):
    """Abstract check class which only builds an advice, and passes when there is nothing to advise."""

    def execute(self) -> Result:
        message = self.build_message()
        return Result(self.ID, is_ok=not message, message=message)

    @abstractmethod
    def build_message(self) -> str:
        """Build the advice, or an empty string when the project follows it or the check doesn't apply."""
        raise NotImplementedError  # pragma: no cover
