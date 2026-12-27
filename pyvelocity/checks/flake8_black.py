# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements check about Flake8's compatibility with Black."""

from __future__ import annotations

from typing import ClassVar

from pyvelocity.checks import AdviceCheck


class Flake8Black(AdviceCheck):
    """Check that Flake8 doesn't report the code format of Black, which Ruff's formatter follows as well."""

    ID = "flake8-black"
    # Rules that Black's documentation tells to disable, except E501, which the line-length check covers:
    # - Using Black with other tools - Black documentation
    #   https://black.readthedocs.io/en/stable/guides/using_black_with_other_tools.html#pycodestyle
    # E704, which also reports the format of Black, isn't included, since Flake8 ignores it unless `ignore` overrides
    # its defaults.
    INCOMPATIBLE_CODES: ClassVar[tuple[str, ...]] = ("E203", "E701")

    def build_message(self) -> str:
        conflicts = self.list_conflicts()
        if not conflicts:
            return ""
        # Joined the same way as the ruff-external check, since B907 in flake8-bugbear reports quotes in an f-string.
        codes = '"' + '", "'.join(conflicts) + '"'
        return (
            f"Flake8 reports code formatted by Black and Ruff. Ignore it by adding {codes} to extend_ignore "
            "in [tool.flake8]"
        )

    def list_conflicts(self) -> list[str]:
        """List the enabled Flake8 rules that report the format of the formatter in use."""
        flake8 = self.configurations.flake8
        if not (flake8.is_configured and self.configurations.uses_black_style):
            return []
        return [code for code in self.INCOMPATIBLE_CODES if flake8.reports(code)]
