# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for ruff-external check."""

import pytest

from pyvelocity.checks.ruff_external import RuffExternal
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles

MESSAGE_PREFIX = (
    'Ruff removes "# noqa" comments for Flake8 plugins as unused (RUF100) or unknown (RUF102). Keep them by adding '
)
MESSAGE_SUFFIX = " to external in [tool.ruff.lint]"
EXTERNAL_NOT_PREVIEW = 'external = ["B950", "DUO", "H"]'
CODES_PREVIEW = '"B043", "B901", "B903", "B909"'


class TestRuffExternal:
    """Test for RuffExternal check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("ruff_external_py_project_toml")
    @pytest.mark.parametrize(
        ("ruff_external_py_project_toml", "expect_message"),
        [
            pytest.param({}, "", id="all-external"),
            pytest.param({"tool.ruff.lint": ('select = ["E"]', "external = []")}, "", id="ruff-noqa-rules-disabled"),
            # Ruff's default selection includes RUF100 but not RUF102.
            pytest.param(
                {"tool.ruff.lint": ("external = []",)},
                MESSAGE_PREFIX + CODES_PREVIEW + MESSAGE_SUFFIX,
                id="ruff-default-selection",
            ),
            pytest.param({"tool.flake8": None, "tool.ruff.lint": ('select = ["ALL"]',)}, "", id="flake8-not-used"),
            pytest.param(
                {"tool.ruff.lint": ('select = ["ALL"]',)},
                MESSAGE_PREFIX + CODES_PREVIEW + ', "B950", "DUO", "H"' + MESSAGE_SUFFIX,
                id="external-missing",
            ),
            # select, not extend-select, enables only one of RUF100 and RUF102, since the default selection includes
            # RUF100.
            pytest.param(
                {"tool.ruff.lint": ('select = ["RUF100"]', "external = []")},
                MESSAGE_PREFIX + CODES_PREVIEW + MESSAGE_SUFFIX,
                id="ruff-unused-noqa-only",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["RUF102"]', "external = []")},
                MESSAGE_PREFIX + '"B950", "DUO", "H"' + MESSAGE_SUFFIX,
                id="ruff-unknown-rule-in-noqa-only",
            ),
            pytest.param(
                {"tool.flake8": ("max_line_length = 109",), "tool.ruff.lint": ('select = ["ALL"]', "external = []")},
                MESSAGE_PREFIX + '"B043", "DUO", "H"' + MESSAGE_SUFFIX,
                id="flake8-b9-not-selected",
            ),
            # flake8-bugbear needs a prefix of at least 2 characters, so "B" alone doesn't select B9 warnings.
            pytest.param(
                {
                    "tool.flake8": ('extend_select = ["B", "B901"]',),
                    "tool.ruff.lint": ('select = ["ALL"]', "external = []"),
                },
                MESSAGE_PREFIX + '"B043", "B901", "DUO", "H"' + MESSAGE_SUFFIX,
                id="flake8-b9-selected-by-code",
            ),
            pytest.param(
                {
                    "tool.flake8": ('extend_select = ["B9"]', 'extend_ignore = ["B0", "B9", "H", "DUO"]'),
                    "tool.ruff.lint": ('select = ["ALL"]', "external = []"),
                },
                "",
                id="flake8-plugins-ignored",
            ),
            # lint.external lists code prefixes, so "H3" doesn't cover every code of hacking.
            pytest.param(
                {"tool.ruff.lint": ('select = ["ALL"]', 'external = ["b9", "B04", "DUO", "H3"]')},
                MESSAGE_PREFIX + '"H"' + MESSAGE_SUFFIX,
                id="external-by-prefix",
            ),
            pytest.param(
                {
                    "tool.ruff.lint": None,
                    "tool.ruff": (
                        'select = ["ALL"]',
                        'external = ["B043", "B901", "B903", "B909", "B950", "DUO", "H"]',
                    ),
                },
                "",
                id="external-by-top-level",
            ),
            # Ruff uses the suppression comments of the rules it runs in preview.
            pytest.param(
                {"tool.ruff.lint": ('select = ["ALL"]', "preview = true", EXTERNAL_NOT_PREVIEW)},
                "",
                id="ruff-preview-runs-rules",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["RUF"]', "preview = true", EXTERNAL_NOT_PREVIEW)},
                MESSAGE_PREFIX + CODES_PREVIEW + MESSAGE_SUFFIX,
                id="ruff-preview-rules-not-selected",
            ),
            pytest.param(
                {"tool.ruff": ("preview = true",), "tool.ruff.lint": ('select = ["ALL"]', EXTERNAL_NOT_PREVIEW)},
                "",
                id="ruff-preview-by-top-level",
            ),
            pytest.param(
                {
                    "tool.ruff": ("preview = true",),
                    "tool.ruff.lint": ('select = ["ALL"]', "preview = false", EXTERNAL_NOT_PREVIEW),
                },
                MESSAGE_PREFIX + CODES_PREVIEW + MESSAGE_SUFFIX,
                id="ruff-preview-disabled-for-lint",
            ),
        ],
        indirect=["ruff_external_py_project_toml"],
    )
    def test_execute(configuration_files: ConfigurationFiles, expect_message: str) -> None:
        """Test that the check reports the Flake8 plugin codes missing from lint.external."""
        result = RuffExternal(configuration_files, Configurations(configuration_files)).execute()
        assert result.id == RuffExternal.ID
        assert result.message == expect_message
        assert result.is_ok is (not expect_message)
