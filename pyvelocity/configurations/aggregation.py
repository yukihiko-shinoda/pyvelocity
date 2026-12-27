# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements aggregation of tools."""

from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.tools.bandit import Bandit
from pyvelocity.configurations.tools.black import Black
from pyvelocity.configurations.tools.coverage import Coverage
from pyvelocity.configurations.tools.docformatter import Docformatter
from pyvelocity.configurations.tools.flake8 import Flake8
from pyvelocity.configurations.tools.isort import Isort
from pyvelocity.configurations.tools.mypy import Mypy
from pyvelocity.configurations.tools.pylint import Pylint
from pyvelocity.configurations.tools.pytest import Pytest
from pyvelocity.configurations.tools.pyvelocity import Pyvelocity
from pyvelocity.configurations.tools.ruff import Ruff


# Reason: Pylint asks to group the attributes, although each of them is an independent supported tool:
# - too-many-instance-attributes / R0902 - Pylint documentation
#   https://pylint.readthedocs.io/en/stable/user_guide/messages/refactor/too-many-instance-attributes.html
# pylint: disable-next=too-many-instance-attributes
class Configurations:
    """Aggregation of tools."""

    def __init__(self, configuration_files: ConfigurationFiles) -> None:
        self.bandit = Bandit(configuration_files)
        self.black = Black(configuration_files)
        self.coverage = Coverage(configuration_files)
        self.docformatter = Docformatter(configuration_files)
        self.flake8 = Flake8(configuration_files)
        self.isort = Isort(configuration_files)
        self.mypy = Mypy(configuration_files)
        self.pylint = Pylint(configuration_files)
        self.pytest = Pytest(configuration_files)
        self.pyvelocity = Pyvelocity(configuration_files)
        self.ruff = Ruff(configuration_files)

    @property
    def uses_black_style(self) -> bool:
        # Ruff is regarded as a formatter as well, since pyproject.toml doesn't tell whether only its linter is used.
        return self.black.is_configured or self.ruff.is_configured

    def ruff_sorts_imports_reported_by(self, flake8_code: str) -> bool:
        """Return whether both Ruff and the Flake8 rule of the code check the style of imports."""
        ruff_sorts_imports = self.ruff.is_configured and self.ruff.lint.sorts_imports
        return ruff_sorts_imports and self.flake8.is_configured and self.flake8.reports(flake8_code)
