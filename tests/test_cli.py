# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for `pyvelocity` package."""

# Reason: Accept risk of using subprocess.
from pathlib import Path
from subprocess import run  # nosec B404
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from pyvelocity import cli
from pyvelocity.checks import Result
from pyvelocity.checks.aggregation import Results


def test_echo_success() -> None:
    cli.echo_success()


def test_echo_success_in_subprocess(temp_setup_py: Path) -> None:
    """Function echo_success() should fallback to no emoji.

    When echo emoji in subprocess on Windows, Following error raised:
      UnicodeEncodeError: 'charmap' codec can't encode characters in position 21-22
    Pyvelocity may be used in CI and it may be used in subprocess.
    see:
    - UnicodeEncodeError on Windows when there are Unicode chars in the help message
       · Issue #2121 · pallets/click
      https://github.com/pallets/click/issues/2121
    - UnicodeEncodeError in Windows agent CI pipelines
      https://gist.github.com/NodeJSmith/e7e37f2d3f162456869f015f842bcf15
    """
    # Ensure setup.py exists for legacy files check
    assert temp_setup_py.exists()

    # Reason: Accept risk of using subprocess.
    completed_process = run(  # nosec B603 B607
        "pyvelocity",  # noqa: S607
        check=False,  # Don't check return code since legacy files cause exit code 3
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    # The project has setup.py, so legacy files check will return exit code 3
    expected_exit_code_with_legacy_files = 3
    assert completed_process.returncode == expected_exit_code_with_legacy_files
    assert "Legacy setup files found: setup.py" in completed_process.stdout


@pytest.mark.parametrize(
    ("files", "expect_exit_code", "expect_message"),
    [
        (
            ["pyproject_success.toml"],
            3,
            ("README.md file not found\nError: Looks there are some of improvements.\n"),
        ),
        (
            ["pyproject_error.toml"],
            3,
            (
                "Line length are not consistent.\n"
                "\tMost common = 119\n"
                "\tpyproject.toml tool.docformatter wrap-summaries = 118\n"
                "\tFlake8 tool default max-line-length = 79 (B950 in flake8-bugbear allows up to: 86)\n"
                "\tpyproject.toml tool.ruff line-length = 118\n"
                'B950 in flake8-bugbear is not enabled. Enable it by adding "B9" to extend_select in [tool.flake8]\n'
                "Pylint line-too-long is enabled although B950 in flake8-bugbear checks line length. "
                'Disable it by adding "line-too-long" to disable in [tool.pylint]\n'
                "Flake8 E501 is enabled although B950 in flake8-bugbear checks line length. "
                'Disable it by adding "E501" to extend_ignore in [tool.flake8]\n'
                "Ruff replaces isort, Black, autoflake, and pydocstyle. "
                "Migrate to Ruff, and remove: [tool.isort], [tool.black]\n"
                'Ruff C901 in mccabe is not enabled. Enable it by adding "C90" to extend-select in [tool.ruff.lint], '
                "and set max-complexity in [tool.ruff.lint.mccabe] if needed\n"
                "Python version classifiers don't match requires-python '>=3.5': missing classifiers: "
                "Programming Language :: Python :: 3.10, "
                "Programming Language :: Python :: 3.11, "
                "Programming Language :: Python :: 3.12, "
                "Programming Language :: Python :: 3.13, "
                "Programming Language :: Python :: 3.14, "
                "Programming Language :: Python :: 3.15\n"
                "README.md file not found\n"
                "Error: Looks there are some of improvements.\n"
            ),
        ),
    ],
)
def test_command_line_interface(configured_cli_runner: CliRunner, expect_exit_code: int, expect_message: str) -> None:
    """Test the CLI."""
    result = configured_cli_runner.invoke(cli.main)
    assert result.exit_code == expect_exit_code
    assert result.output == expect_message


class TestMain:
    """Tests for the CLI entry point."""

    @staticmethod
    @pytest.mark.parametrize(
        ("files", "cli_runner_with_setup_cfg"),
        [(["pyproject_success.toml"], "[flake8]\nmax-line-length = 119\n")],
        indirect=["cli_runner_with_setup_cfg"],
    )
    def test_setup_cfg_with_flake8_section(cli_runner_with_setup_cfg: CliRunner) -> None:
        """The CLI warns about setup.cfg, and hints to move its [flake8] section, before the other results."""
        result = cli_runner_with_setup_cfg.invoke(cli.main)
        expected_exit_code = 3
        assert result.exit_code == expected_exit_code
        assert result.output == (
            "Legacy setup files found: setup.cfg. Use pyproject.toml instead.\n"
            "setup.cfg has [flake8] section, which pyvelocity doesn't read. "
            "Move it to [tool.flake8] in pyproject.toml, and install Flake8-pyproject "
            "(https://pypi.org/project/Flake8-pyproject/) so that Flake8 reads it.\n"
            "README.md file not found\n"
            "Error: Looks there are some of improvements.\n"
        )


def test_cli_success_path(successful_result: Result) -> None:
    """Test the CLI success path to cover echo_success call."""
    # Mock all checks to return successful results
    successful_results = Results([successful_result])

    with (
        # To prevent real checks from running;
        # they trigger setuptools DEBUG logs that close Click's captured stdout via pytest's live log handler.
        patch("pyvelocity.cli.Checks"),
        patch("pyvelocity.cli.Results", return_value=successful_results),
        patch("pyvelocity.cli.echo_success") as mock_echo_success,
    ):
        runner = CliRunner()
        result = runner.invoke(cli.main)

        assert result.exit_code == 0
        mock_echo_success.assert_called_once()


def test_help() -> None:
    runner = CliRunner()
    help_result = runner.invoke(cli.main, ["--help"])
    assert help_result.exit_code == 0
    assert "--help  Show this message and exit." in help_result.output
