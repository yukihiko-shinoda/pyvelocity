# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for pylint configuration sections."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pyvelocity.configurations.files.py_project_toml import WHERE_PY_PROJECT_TOML
from pyvelocity.configurations.files.py_project_toml import PyProjectToml
from pyvelocity.configurations.files.sections.pylint import DisabledMessages
from pyvelocity.configurations.files.sections.pylint import PyProjectTomlPylintFactory


class TestPyProjectTomlPylintFactory:
    @staticmethod
    @pytest.mark.usefixtures("configured_tmp_path")
    @pytest.mark.parametrize("files", [("pyproject_success.toml", "setup_success.cfg")])
    def test_none() -> None:
        py_project_toml = PyProjectToml(Path(WHERE_PY_PROJECT_TOML))
        tool: dict[str, dict[str, Any] | None] = {}
        assert PyProjectTomlPylintFactory.create(py_project_toml, "node", tool) is None

    @staticmethod
    @pytest.mark.usefixtures("configured_tmp_path")
    @pytest.mark.parametrize("files", [("pyproject_success.toml", "setup_success.cfg")])
    @pytest.mark.parametrize(
        ("config", "expected"),
        [
            ({"disable": ["line-too-long"]}, True),
            ({"messages control": {"disable": "C0301"}}, True),
            ({"main": {"disable": "C"}}, True),
            ({"disable": "all"}, True),
            ({"disable": ["missing-docstring"]}, False),
            ({"format": {"max-line-length": 119}}, False),
        ],
    )
    def test_disables_line_too_long(config: dict[str, Any], *, expected: bool) -> None:
        py_project_toml = PyProjectToml(Path(WHERE_PY_PROJECT_TOML))
        pylint = PyProjectTomlPylintFactory.create(py_project_toml, "tool", {"pylint": config})
        assert pylint is not None
        assert pylint.disables_line_too_long() is expected


class TestDisabledMessages:
    @staticmethod
    @pytest.mark.parametrize(
        ("config", "expected"),
        [
            ({}, frozenset()),
            ({"disable": ["line-too-long", "C0114"]}, frozenset({"line-too-long", "c0114"})),
            ({"disable": "line-too-long, C0114,"}, frozenset({"line-too-long", "c0114"})),
            (
                {
                    "disable": ["fixme"],
                    "messages control": {"disable": ["line-too-long"]},
                    "basic": {"good-names": "i"},
                },
                frozenset({"fixme", "line-too-long"}),
            ),
        ],
    )
    def test_collect(config: dict[str, Any], expected: frozenset[str]) -> None:
        assert DisabledMessages(config).collect() == expected
