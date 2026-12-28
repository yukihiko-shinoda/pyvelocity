# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for flake8-black check."""

import pytest

from pyvelocity.checks.flake8_black import Flake8Black
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE_BOTH = (
    'Flake8 reports code formatted by Black and Ruff. Ignore it by adding "E203", "E701" to extend_ignore '
    "in [tool.flake8]"
)
MESSAGE_E701 = (
    'Flake8 reports code formatted by Black and Ruff. Ignore it by adding "E701" to extend_ignore in [tool.flake8]'
)
MESSAGE_IGNORED_BY_DEFAULT = (
    'Flake8 reports code formatted by Black and Ruff. Ignore it by adding "E704", "W503" to extend_ignore '
    "in [tool.flake8]"
)
MESSAGE_E704 = (
    'Flake8 reports code formatted by Black and Ruff. Ignore it by adding "E704" to extend_ignore in [tool.flake8]'
)


class TestFlake8Black:
    """Test for Flake8Black check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message"),
        [
            pytest.param(
                {"tool.flake8": ('extend_ignore = ["E203", "E701"]',), "tool.ruff": ()},
                "",
                id="both-ignored",
            ),
            pytest.param(
                {"tool.flake8": ('ignore = ["E2", "E7", "W5"]',), "tool.ruff": ()},
                "",
                id="ignored-by-prefix",
            ),
            pytest.param({"tool.flake8": ('select = ["F", "B9"]',), "tool.ruff": ()}, "", id="not-selected"),
            pytest.param(
                {"tool.flake8": ('extend_ignore = ["E203"]',), "tool.ruff": ()},
                MESSAGE_E701,
                id="one-ignored",
            ),
            # Flake8 ignores E704 and W503 by default, unless either of ignore or select overrides it.
            pytest.param(
                {"tool.flake8": ('ignore = ["E203", "E701"]',), "tool.ruff": ()},
                MESSAGE_IGNORED_BY_DEFAULT,
                id="default-overridden-by-ignore",
            ),
            pytest.param(
                {"tool.flake8": ('ignore = ["E203", "E701"]', 'extend_ignore = ["E704", "W503"]'), "tool.ruff": ()},
                "",
                id="all-ignored",
            ),
            pytest.param(
                {"tool.flake8": ('select = ["E", "W"]', 'extend_ignore = ["E203", "E701"]'), "tool.ruff": ()},
                MESSAGE_IGNORED_BY_DEFAULT,
                id="default-overridden-by-select",
            ),
            pytest.param(
                {"tool.flake8": ('extend_select = ["E7"]', 'extend_ignore = ["E203", "E701"]'), "tool.ruff": ()},
                MESSAGE_E704,
                id="default-overridden-by-extend-select",
            ),
            pytest.param({"tool.flake8": (), "tool.ruff": ()}, MESSAGE_BOTH, id="not-ignored-with-ruff"),
            pytest.param({"tool.flake8": (), "tool.black": ()}, MESSAGE_BOTH, id="not-ignored-with-black"),
            pytest.param({"tool.flake8": ()}, "", id="formatter-not-used"),
            pytest.param({"tool.ruff": ()}, "", id="flake8-not-used"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports the enabled Flake8 rules that conflict with the formatter in use."""
        result = Flake8Black(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == Flake8Black.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
