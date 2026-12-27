# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for project."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from packaging.specifiers import InvalidSpecifier
from packaging.specifiers import SpecifierSet

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.constants import LATEST_PYTHON_VERSION


class RequiresPythonAnalyzer:
    """Specification of `requires-python`, such as `>=3.10,<3.15`.

    A minor version is regarded as supported when the specification allows any of its micro versions, since classifiers
    can't express micro versions. For example, both `<=3.12` and `>=3.12.1` support 3.12.
    """

    LATEST_PYTHON_2_MINOR: ClassVar[int] = 7
    # Any number is enough as long as it is larger than the last micro version of every minor version.
    MICRO_VERSIONS: ClassVar[range] = range(100)

    def __init__(self, value: str) -> None:
        self.specifiers = self.parse(value)

    @staticmethod
    def parse(value: str) -> SpecifierSet | None:
        try:
            return SpecifierSet(value)
        except InvalidSpecifier:
            return None

    def supports(self, version: str) -> bool:
        """Return whether the specification allows the version, such as 3.10."""
        if self.specifiers is None:
            return False
        return any(self.specifiers.contains(f"{version}.{micro}") for micro in self.MICRO_VERSIONS)

    def list_supported_versions(self) -> set[str]:
        """List the versions the specification allows, up to the latest one, or nothing when it can't be parsed."""
        latest_minor = int(LATEST_PYTHON_VERSION.split(".")[1])
        versions = [f"2.{minor}" for minor in range(self.LATEST_PYTHON_2_MINOR + 1)]
        versions += [f"3.{minor}" for minor in range(latest_minor + 1)]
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
