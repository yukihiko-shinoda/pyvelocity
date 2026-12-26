# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements legacy-setup-files check."""

import configparser
from pathlib import Path

from pyvelocity.checks import Check
from pyvelocity.checks import Result

SETUP_PY = "setup.py"
SETUP_CFG = "setup.cfg"


class LegacySetupFiles(Check):
    """Checks that neither setup.py nor setup.cfg is used."""

    ID = "legacy-setup-files"
    MESSAGE_FLAKE8 = (
        "setup.cfg has [flake8] section, which pyvelocity doesn't read. "
        "Move it to [tool.flake8] in pyproject.toml, and install Flake8-pyproject "
        "(https://pypi.org/project/Flake8-pyproject/) so that Flake8 reads it."
    )

    def execute(self) -> Result:
        """Execute the legacy setup files check."""
        legacy_files = [name for name in (SETUP_PY, SETUP_CFG) if Path(name).exists()]

        if not legacy_files:
            return Result(self.ID, is_ok=True, message="")

        files_list = ", ".join(legacy_files)
        message = f"Legacy setup files found: {files_list}. Use pyproject.toml instead."
        if SETUP_CFG in legacy_files and self._has_flake8_section():
            message += f"\n{self.MESSAGE_FLAKE8}"

        return Result(self.ID, is_ok=False, message=message)

    @staticmethod
    def _has_flake8_section() -> bool:
        """Return whether setup.cfg has a [flake8] section, treating an unparsable file as having none."""
        parser = configparser.ConfigParser()
        try:
            parser.read(SETUP_CFG, encoding="utf-8")
        except configparser.Error:
            return False
        return parser.has_section("flake8")
