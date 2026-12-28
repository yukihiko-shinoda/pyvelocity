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
    """Result of a check."""

    id: str
    is_ok: bool
    message: str

    @property
    def labeled_message(self) -> str:
        """Return the message with the check ID, which users write in `filter`, at the head of each line.

        Lines indented by a tab are left as they are, since they are details of the line above.
        """
        # Not only the first line, since some checks such as line-length report several advices, one per line.
        return "\n".join(
            line if line.startswith("\t") else f"[{self.id}] {line}" for line in self.message.splitlines()
        )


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
