# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about tools which Ruff replaces."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import AdviceCheck


class RuffMigration(AdviceCheck):
    """Check that tools which Ruff has fully replaced are not used."""

    ID = "ruff-migration"
    # Tools that pyvelocity's best practice recommends migrating to Ruff:
    # - https://zenn.dev/y_shinoda/articles/python-development-settings-pyproject-toml
    REPLACED_TOOLS: ClassVar[tuple[str, ...]] = ("isort", "black", "autoflake", "pydocstyle")

    def build_message(self) -> str:
        """Build the advice, listing the sections of the replaced tools."""
        py_project_toml = self.configuration_files.py_project_toml
        if py_project_toml is None:
            return ""
        sections = [f"[tool.{tool}]" for tool in self.REPLACED_TOOLS if tool in py_project_toml.tool_names]
        if not sections:
            return ""
        return (
            "Ruff replaces isort, Black, autoflake, and pydocstyle. "
            f"Migrate to Ruff, and remove: {', '.join(sections)}"
        )
