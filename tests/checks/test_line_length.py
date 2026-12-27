# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for line length check."""

import pytest

from pyvelocity.checks.line_length import Flake8Parameter
from pyvelocity.checks.line_length import LineLength
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.files.sections import ConfigurationFileParameter


class TestLineLength:
    """Test for LineLength check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("line_length_py_project_toml")
    @pytest.mark.parametrize(
        ("line_length_py_project_toml", "expect_message", "expect_is_ok"),
        [
            # Pylint's default max-line-length 100 is ignored since line-too-long is disabled.
            pytest.param({}, "", True, id="all-passed"),
            # flake8 selects codes by prefix, case-insensitively, from a comma-separated string as well.
            pytest.param(
                {"tool.flake8": ("max_line_length = 109", 'select = "E,F,W,b950"', 'ignore = "w503, e501"')},
                "",
                True,
                id="flake8-codes-by-string",
            ),
            pytest.param(
                {"tool.flake8": ("max_line_length = 109", 'extend_ignore = ["E501"]')},
                'B950 in flake8-bugbear is not enabled. Enable it by adding "B9" to extend_select in [tool.flake8]',
                False,
                id="flake8-b950-not-selected",
            ),
            pytest.param(
                {"tool.flake8": ("max_line_length = 108", 'extend_select = ["B9"]', 'extend_ignore = ["E501"]')},
                (
                    "Line length are not consistent.\n"
                    "\tMost common = 119\n"
                    "\tpyproject.toml tool.flake8 max-line-length = 108 (B950 in flake8-bugbear allows up to: 118)"
                ),
                False,
                id="flake8-max-line-length-108",
            ),
            pytest.param(
                {"tool.pylint": None, "tool.pylint.format": ("max-line-length = 119",)},
                (
                    "Pylint line-too-long is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "line-too-long" to disable in [tool.pylint]'
                ),
                False,
                id="pylint-line-too-long-enabled",
            ),
            pytest.param(
                {"tool.pylint.format": ("max-line-length = 119",)},
                (
                    "pyproject.toml tool.pylint.format max-line-length = 119 is unused "
                    "since Pylint line-too-long is disabled. Remove it"
                ),
                False,
                id="pylint-max-line-length-unused",
            ),
            # Options in [tool.ruff.lint] take precedence over their deprecated forms in [tool.ruff].
            pytest.param(
                {
                    "tool.ruff": ("line-length = 119", 'select = ["E"]'),
                    "tool.ruff.lint": ('select = ["ALL"]', 'ignore = ["E501"]'),
                },
                "",
                True,
                id="ruff-e501-ignored",
            ),
            pytest.param(
                {"tool.ruff.lint": ('select = ["ALL"]',)},
                (
                    "Ruff E501 is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "E501" to ignore in [tool.ruff.lint]'
                ),
                False,
                id="ruff-e501-enabled",
            ),
            # The deprecated form placed directly in [tool.ruff] still applies.
            pytest.param(
                {"tool.ruff": ("line-length = 119", 'select = ["E"]')},
                (
                    "Ruff E501 is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "E501" to ignore in [tool.ruff.lint]'
                ),
                False,
                id="ruff-e501-enabled-by-top-level",
            ),
            pytest.param(
                {"tool.flake8": ("max_line_length = 109", 'extend_select = ["B9"]')},
                (
                    "Flake8 E501 is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "E501" to extend_ignore in [tool.flake8]'
                ),
                False,
                id="flake8-e501-enabled",
            ),
            # With black = true, docformatter wraps at 88 by default, instead of 72 (descriptions) and 79 (summaries).
            pytest.param(
                {
                    "tool.docformatter": ("black = true",),
                    "tool.flake8": ("max_line_length = 80", 'extend_select = ["B9"]', 'extend_ignore = ["E501"]'),
                    "tool.ruff": ("line-length = 88",),
                },
                "",
                True,
                id="docformatter-default-with-black",
            ),
            pytest.param(
                {"tool.docformatter": ("black = true", "wrap-descriptions = 119")},
                (
                    "Line length are not consistent.\n"
                    "\tMost common = 119\n"
                    "\tdocformatter tool default wrap summaries = 88"
                ),
                False,
                id="docformatter-one-default-with-black",
            ),
            pytest.param(
                {"tool.docformatter": ("wrap-descriptions = 119",)},
                (
                    "Line length are not consistent.\n"
                    "\tMost common = 119\n"
                    "\tdocformatter tool default wrap summaries = 79"
                ),
                False,
                id="docformatter-one-default-without-black",
            ),
            # Tools without their sections are regarded as unused, so their defaults are neither compared nor advised.
            pytest.param(
                {"tool.docformatter": None, "tool.flake8": None, "tool.pylint": None},
                "",
                True,
                id="only-ruff",
            ),
            pytest.param(
                {"tool.docformatter": None, "tool.flake8": None, "tool.pylint": None, "tool.ruff": None},
                "",
                True,
                id="no-tool",
            ),
            pytest.param(
                {
                    "tool.docformatter": None,
                    "tool.flake8": None,
                    "tool.pylint": None,
                    "tool.pylint.format": ("max-line-length = 119",),
                    "tool.ruff.lint": ('select = ["E"]',),
                },
                "",
                True,
                id="without-flake8",
            ),
            pytest.param(
                {"tool.flake8": None, "tool.pylint": None, "tool.pylint.format": ("max-line-length = 100",)},
                (
                    "Line length are not consistent.\n"
                    "\tMost common = 119\n"
                    "\tpyproject.toml tool.pylint.format max-line-length = 100"
                ),
                False,
                id="without-flake8-inconsistent",
            ),
            pytest.param(
                {"tool.flake8": None, "tool.pylint.format": ("max-line-length = 119",)},
                (
                    "pyproject.toml tool.pylint.format max-line-length = 119 is unused "
                    "since Pylint line-too-long is disabled. Remove it"
                ),
                False,
                id="without-flake8-pylint-max-line-length-unused",
            ),
            pytest.param({"tool.pylint": None}, "", True, id="without-pylint"),
            # An empty section means that the tool is used with its defaults.
            pytest.param(
                {"tool.pylint": ()},
                (
                    "Line length are not consistent.\n"
                    "\tMost common = 119\n"
                    "\tPylint tool default max-line-length = 100\n"
                    "Pylint line-too-long is enabled although B950 in flake8-bugbear checks line length. "
                    'Disable it by adding "line-too-long" to disable in [tool.pylint]'
                ),
                False,
                id="pylint-section-empty",
            ),
        ],
        indirect=["line_length_py_project_toml"],
    )
    def test_execute(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
        expect_message: str,
        *,
        expect_is_ok: bool,
    ) -> None:
        """Tests that flake8 max_line_length is compared by the longest line B950 allows."""
        result = LineLength(configuration_files, configurations).execute()
        assert result.message == expect_message
        assert result.is_ok == expect_is_ok


class TestFlake8Parameter:
    """Test for Flake8Parameter."""

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    @pytest.mark.parametrize(
        ("max_line_length", "expected"),
        [
            (79, 86),
            (80, 88),
            (108, 118),
            (109, 119),
            (110, 121),
        ],
    )
    def test_calculate_bugbear_b950_max_allowed(
        configurations: Configurations,
        max_line_length: int,
        expected: int,
    ) -> None:
        """Tests that the value is the floor of max_line_length * 1.1, the longest line B950 allows."""
        default = configurations.flake8.max_line_length
        parameter = Flake8Parameter(ConfigurationFileParameter(default.where, default.name, max_line_length))
        assert parameter.calculate_bugbear_b950_max_allowed() == expected
