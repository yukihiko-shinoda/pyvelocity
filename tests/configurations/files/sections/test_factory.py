# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for configurations files sections factory.py."""

import pytest

from pyvelocity.configurations.files import ConfigurationFile
from pyvelocity.configurations.files.sections.black import Black
from pyvelocity.configurations.files.sections.factory import SectionFactory


class TestSectionFactory:
    @staticmethod
    @pytest.mark.parametrize(
        "config",
        [
            {"line-length": 88},
            {"line_length": 88},
        ],
    )
    def test_create_configuration_parameter(mock_config_file: ConfigurationFile, config: dict[str, int]) -> None:
        """The parameter is found whether its key is spelled with hyphens or underscores."""
        factory = SectionFactory(mock_config_file, None, Black, config)
        param = factory.create_configuration_parameter("line-length")

        assert param.name == "line-length"
        expected_value = 88
        assert param.value == expected_value
        assert str(param.where) == "test.toml black"

    @staticmethod
    def test_create_configuration_parameter_missing(mock_config_file: ConfigurationFile) -> None:
        factory = SectionFactory(mock_config_file, None, Black, {})
        param = factory.create_configuration_parameter("line-length")

        assert param.value is None
