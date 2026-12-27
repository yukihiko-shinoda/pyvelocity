# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for coverage."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section


@dataclass
class Coverage(Section):
    """Section of coverage."""

    NAME: ClassVar[str] = "coverage"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["report"]
    report: ConfigurationFileParameter[dict[str, Any] | None]

    def excludes_type_checking(self) -> bool:
        """Return whether coverage excludes `if TYPE_CHECKING:` blocks."""
        report = self.report.value or {}
        # Since version 7.10.0, coverage excludes them by default, and `exclude_lines` replaces the default.
        if "exclude_lines" not in report:
            return True
        patterns = [*report["exclude_lines"], *report.get("exclude_also", [])]
        return any(re.search(pattern, "if TYPE_CHECKING:") for pattern in patterns)
