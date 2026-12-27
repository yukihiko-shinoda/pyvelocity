# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements pyproject.toml."""

import sys
from pathlib import Path

from pyvelocity.configurations.files import ConfigurationFile
from pyvelocity.configurations.files.sections.bandit import Bandit
from pyvelocity.configurations.files.sections.black import Black
from pyvelocity.configurations.files.sections.coverage import Coverage
from pyvelocity.configurations.files.sections.docformatter import Docformatter
from pyvelocity.configurations.files.sections.factory import PyProjectTomlSectionFactory
from pyvelocity.configurations.files.sections.flake8 import Flake8
from pyvelocity.configurations.files.sections.isort import Isort
from pyvelocity.configurations.files.sections.mypy import Mypy
from pyvelocity.configurations.files.sections.project import Project
from pyvelocity.configurations.files.sections.pylint import PyProjectTomlPylintFactory
from pyvelocity.configurations.files.sections.pytest import Pytest
from pyvelocity.configurations.files.sections.pyvelocity import Pyvelocity
from pyvelocity.configurations.files.sections.ruff import PyProjectTomlRuffFactory
from pyvelocity.configurations.files.sections.setuptools import Setuptools

# tomllib is the standard library version of tomli since Python 3.11, with the same API.
if sys.version_info >= (3, 11):
    import tomllib
# Only Python 3.10 runs this branch, so coverage measured on Python 3.11 or later can't reach it.
else:  # pragma: no cover
    import tomli as tomllib

WHERE_PY_PROJECT_TOML = "pyproject.toml"


# Reason: Specification of pyproject.toml . pylint: disable=too-many-instance-attributes
class PyProjectToml(ConfigurationFile):
    """pyproject.toml."""

    def __init__(self, path_py_project_toml: Path) -> None:
        super().__init__()
        parsed_toml = tomllib.loads(path_py_project_toml.read_text(encoding="utf-8"))
        node_tool = "tool"
        tool = parsed_toml.get(node_tool, {})
        self.bandit = PyProjectTomlSectionFactory.create(self, node_tool, Bandit, tool)
        self.black = PyProjectTomlSectionFactory.create(self, node_tool, Black, tool)
        self.coverage = PyProjectTomlSectionFactory.create(self, node_tool, Coverage, tool)
        self.docformatter = PyProjectTomlSectionFactory.create(self, node_tool, Docformatter, tool)
        self.flake8 = PyProjectTomlSectionFactory.create(self, node_tool, Flake8, tool)
        self.isort = PyProjectTomlSectionFactory.create(self, node_tool, Isort, tool)
        self.mypy = PyProjectTomlSectionFactory.create(self, node_tool, Mypy, tool)
        self.pylint = PyProjectTomlPylintFactory.create(self, node_tool, tool)
        self.pytest = PyProjectTomlSectionFactory.create(self, node_tool, Pytest, tool)
        self.pyvelocity = PyProjectTomlSectionFactory.create(self, node_tool, Pyvelocity, tool)
        self.ruff = PyProjectTomlRuffFactory.create(self, node_tool, tool)
        self.setuptools = PyProjectTomlSectionFactory.create(self, node_tool, Setuptools, tool)

        # Project section is at root level, not under [tool]
        self.project = PyProjectTomlSectionFactory.create(self, None, Project, parsed_toml)

    @property
    def name(self) -> str:
        return WHERE_PY_PROJECT_TOML
