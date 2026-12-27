# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements section for pytest."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section


@dataclass
class Pytest(Section):
    """Section of pytest."""

    NAME: ClassVar[str] = "pytest"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["markers", "ini_options"]
    markers: ConfigurationFileParameter[list[str] | None]
    ini_options: ConfigurationFileParameter[dict[str, Any] | None]

    def list_markers(self) -> list[str]:
        """List the names of the registered markers."""
        # pytest reads options from `[tool.pytest]` since version 9.0, or from `[tool.pytest.ini_options]`.
        markers = self.markers.value or (self.ini_options.value or {}).get("markers", [])
        lines = markers.splitlines() if isinstance(markers, str) else markers
        # Each marker is given as its name, optionally followed by its arguments and its description, such as
        # "slow(reason): marks tests as slow".
        return [line.split(":")[0].split("(")[0].strip() for line in lines]
