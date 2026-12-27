# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements requires-python check."""

from pyvelocity.checks import Check
from pyvelocity.checks import Result
from pyvelocity.configurations.files.sections.project import Project
from pyvelocity.configurations.files.sections.project import RequiresPythonAnalyzer
from pyvelocity.constants import LATEST_PYTHON_VERSION


class RequiresPython(Check):
    """Check that requires-python includes the latest Python version."""

    ID = "requires-python"

    def execute(self) -> Result:
        if self.configuration_files.py_project_toml is None:
            return Result(self.ID, is_ok=False, message="pyproject.toml is required for requires-python check")

        if self.configuration_files.py_project_toml.project is None:
            return Result(self.ID, is_ok=False, message="Project section is missing in pyproject.toml")

        return self._check_requires_python(self.configuration_files.py_project_toml.project)

    def _check_requires_python(self, project: Project) -> Result:
        """Check that requires-python includes the latest Python version."""
        requires_python_value = project.requires_python.value
        if requires_python_value is None:
            return Result(
                self.ID,
                is_ok=False,
                message="requires-python field is missing in [project] section of pyproject.toml",
            )

        if not self.supports_latest_python(requires_python_value):
            message = (
                f"requires-python should support Python {LATEST_PYTHON_VERSION}, "
                f"but found {requires_python_value!r} in [project] section of pyproject.toml"
            )
            return Result(self.ID, is_ok=False, message=message)

        return Result(self.ID, is_ok=True, message="")

    def supports_latest_python(self, requires_python: str) -> bool:
        """Check if the requires-python specification supports the latest Python version."""
        return RequiresPythonAnalyzer(requires_python).supports(LATEST_PYTHON_VERSION)
