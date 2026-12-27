# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for project."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.constants import LATEST_PYTHON_VERSION


class RequiresPythonAnalyzer:
    """Specification of `requires-python`, such as `>=3.10,<3.15`."""

    VERSION: ClassVar[str] = r"(\d+)\.(\d+)"

    def __init__(self, value: str) -> None:
        self.value = value.strip()
        self.greater_equal = self.find_version(f">={self.VERSION}")
        self.less_than = self.find_version(f"<{self.VERSION}")
        self.compatible = self.find_version(f"~={self.VERSION}")
        self.exact = self.find_version(f"^{self.VERSION}$")

    def find_version(self, pattern: str) -> tuple[int, int] | None:
        match = re.search(pattern, self.value)
        return (int(match[1]), int(match[2])) if match else None

    def supports(self, version: str) -> bool:
        """Return whether the specification allows the version, such as 3.10."""
        major, minor = map(int, version.split("."))
        if ">=" in self.value:
            return self.is_in_range((major, minor))
        return (major, minor) == (self.compatible if "~=" in self.value else self.exact)

    def is_in_range(self, version: tuple[int, int]) -> bool:
        if self.greater_equal is None or version < self.greater_equal:
            return False
        return self.less_than is None or version < self.less_than

    def list_supported_versions(self) -> set[str]:
        """List the versions the specification allows, up to the latest one, or nothing when it can't be parsed."""
        minimum = self.greater_equal or self.compatible or self.exact
        if minimum is None:
            return set()
        latest_major, latest_minor = map(int, LATEST_PYTHON_VERSION.split("."))
        versions = {
            f"{major}.{minor}"
            for major in range(minimum[0], latest_major + 1)
            for minor in range(100)
            if (major, minor) <= (latest_major, latest_minor)
        }
        return {version for version in versions if self.supports(version)}


@dataclass
class Project(Section):
    """Represents the [project] section in pyproject.toml configuration files."""

    NAME: ClassVar[str] = "project"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["readme", "requires-python", "classifiers", "keywords"]
    readme: ConfigurationFileParameter[str | None]
    requires_python: ConfigurationFileParameter[str | None]
    classifiers: ConfigurationFileParameter[list[str] | None]
    keywords: ConfigurationFileParameter[list[str] | None]
