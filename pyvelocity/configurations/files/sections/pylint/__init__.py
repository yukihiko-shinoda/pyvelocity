# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements sections for Pylint."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import Any
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.configurations.files.sections.factory import PyProjectTomlSectionFactory

if TYPE_CHECKING:  # pragma: no cover
    from pyvelocity.configurations.files.py_project_toml import PyProjectToml


@dataclass
class Format(Section):
    NAME: ClassVar[str] = "format"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["max-line-length"]
    max_line_length: ConfigurationFileParameter[int | None]


class DisabledMessages:
    """Messages that the `disable` option of Pylint disables.

    Pylint merges the options of every table under `[tool.pylint]` and also reads options placed directly in
    `[tool.pylint]`, so `disable` is collected from all of them. A list value and a comma-separated string are both
    accepted, as Pylint accepts both.
    """

    KEY: ClassVar[str] = "disable"

    def __init__(self, config: dict[str, Any]) -> None:
        self.config = config

    def collect(self) -> frozenset[str]:
        values = [self.config.get(self.KEY)]
        values += [table.get(self.KEY) for table in self.config.values() if isinstance(table, dict)]
        return frozenset(name for value in values for name in self.split(value))

    @staticmethod
    def split(value: object) -> list[str]:
        """Split a `disable` value into lowercase message names, symbols, IDs, or categories."""
        if value is None:
            return []
        items = value if isinstance(value, list) else str(value).split(",")
        names = (str(item).strip().lower() for item in items)
        return [name for name in names if name]


# Reason: Aggregation class. pylint: disable=too-many-instance-attributes
@dataclass
class Pylint:
    """Node of pylint."""

    NAME: ClassVar[str] = "pylint"
    # Ways to disable `line-too-long`: its symbol, its ID, its category (convention), and all messages.
    NAMES_DISABLING_LINE_TOO_LONG: ClassVar[frozenset[str]] = frozenset({"line-too-long", "c0301", "c", "all"})
    main: None
    basic: None
    classes: None
    design: None
    exceptions: None
    format: Format | None
    imports: None
    logging: None
    method_args: None
    miscellaneous: None
    refactoring: None
    similarities: None
    spelling: None
    string: None
    typecheck: None
    variables: None
    broad_try_clause: None
    code_style: None
    deprecated_builtins: None
    parameter_documentation: None
    typing: None
    disabled_messages: frozenset[str]

    def disables_line_too_long(self) -> bool:
        return not self.disabled_messages.isdisjoint(self.NAMES_DISABLING_LINE_TOO_LONG)


class PyProjectTomlPylintFactory:
    """Factory for pylint node."""

    @staticmethod
    def create(
        py_project_toml: PyProjectToml,
        node: str,
        tool: dict[str, dict[str, Any] | None],
    ) -> Pylint | None:
        """Creates node of Pylint."""
        config = tool.get(Pylint.NAME)
        if not config:
            return None
        return Pylint(
            None,
            None,
            None,
            None,
            None,
            PyProjectTomlSectionFactory.create(py_project_toml, f"{node}.{Pylint.NAME}", Format, config),
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            None,
            DisabledMessages(config).collect(),
        )
