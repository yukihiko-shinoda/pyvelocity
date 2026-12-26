# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for pylint tool configuration."""

import pytest

from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.tools.pylint import Format
from pyvelocity.configurations.tools.pylint import Pylint


class TestFormat:
    @staticmethod
    @pytest.mark.usefixtures("configured_tmp_path")
    @pytest.mark.parametrize("files", [["pyproject_success.toml"]])
    def test(configuration_files: ConfigurationFiles) -> None:
        Format(configuration_files)


class TestPylint:
    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("line_length_py_project_toml")
    @pytest.mark.parametrize(
        ("line_length_py_project_toml", "expected"),
        [
            pytest.param({"tool.pylint": None}, True, id="line-too-long-enabled"),
            pytest.param({}, False, id="line-too-long-disabled"),
        ],
        indirect=["line_length_py_project_toml"],
    )
    def test_checks_line_length(configuration_files: ConfigurationFiles, *, expected: bool) -> None:
        assert Pylint(configuration_files).checks_line_length is expected

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_checks_line_length_without_py_project_toml(configuration_files: ConfigurationFiles) -> None:
        assert Pylint(configuration_files).checks_line_length is True
