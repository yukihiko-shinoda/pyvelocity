# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

pyvelocity is a CLI that checks the settings of development tools in a Python project's `pyproject.toml`, and its
`README.md`, for missing or conflicting ones, and tells how to fix each. It only reads files. See
[README.md](README.md) for what each check ensures and when it applies.

The checks follow the best practices in
[this article](https://zenn.dev/y_shinoda/articles/python-development-settings-pyproject-toml), which recommends
migrating from isort, Black, autoflake, and pydocstyle to Ruff. Don't add checks for the settings of these tools.

## Development Commands

| Purpose | Command |
| --- | --- |
| Run fast tests | `uv run invoke test` |
| Run all tests | `uv run invoke test.all` |
| Run tests with coverage | `uv run invoke test.coverage` |
| Run the tests of one check | `uv run pytest tests/checks/test_mypy_strict.py` |
| Run one test case | `uv run pytest "tests/checks/test_mypy_strict.py::TestMypyStrict::test_execute[strict]"` |
| Lint quickly | `uv run invoke lint` |
| Lint by mypy | `uv run invoke lint.mypy` |
| Lint by Pylint | `uv run invoke lint.pylint` |
| Lint by Flake8 | `uv run flake8 pyvelocity tests` |
| Format code | `uv run invoke style` (add `--check` to only check) |
| Build the package | `uv run invoke dist` |
| Run pyvelocity on this project | `uv run pyvelocity` |

Watch out for the following all points:

- `uv run invoke lint` doesn't only report: it also fixes code by Ruff.
- `uv run invoke lint.flake8` fails by an unrecognized argument, so run Flake8 directly as above.
- `uv run invoke lint.deep` includes Semgrep, which `uv sync` doesn't install.
- `uv run pyvelocity` must pass, since this project follows its own checks.

## Architecture

`cli.py` loads the configurations, runs every check in `Checks` (`checks/aggregation.py`), and exits with the status
code 3 when any check fails. A setting reaches a check through the following layers:

```text
pyproject.toml
    |
    v
configurations/files/sections/<tool>.py    parses [tool.<tool>], and interprets its options as the tool does
    |
    v
configurations/files/py_project_toml.py    holds every section, or None for a missing one
    |
    v
configurations/tools/<tool>.py             fills in the tool's defaults, and tells whether the tool is used
    |
    v
configurations/aggregation.py              holds every tool, and answers questions across tools
    |
    v
checks/<check_id>.py                       decides the advice
```

Keep both the `sections` and `tools` layers for every tool, even when the class in `tools` only copies one value. Only
checks that aren't about how a tool behaves, such as those about `[project]`, skip `tools` and read
`self.configuration_files.py_project_toml` directly.

### Checks

- `AdviceCheck` (`checks/__init__.py`) is the base class for a check that gives one advice: `build_message` returns the
  advice, or an empty string to pass. Use `Check` directly only when a check needs several different results.
- A check about a tool usually passes when the tool isn't used (`is_configured` is false), which means that
  `pyproject.toml` doesn't have its section.
- A check detects whether a feature is enabled, and leaves a value that differs per project to the user, such as
  `max-complexity`.
- Users opt out of a check by its `ID` in `filter` of `[tool.pyvelocity]`, so give each independent advice its own
  check.

### Rule selection of Ruff and Flake8

`RuleSelection` and `RuleOptions` (`configurations/files/sections/rule_codes.py`) resolve options such as `select` and
`ignore` as the linters do: the longest matching prefix wins, the ignore side wins a tie, and any ignored prefix
disables a rule enabled only by default. Ruff's `fixable` and `unfixable` resolve in the same way.

`RuffLint` (`configurations/files/sections/ruff.py`) looks up each option by name with `get`, which falls back from
`[tool.ruff.lint]` to the deprecated form in `[tool.ruff]`.

Facts that depend on the version of Ruff, such as the rules enabled by default, are all in
`configurations/files/sections/ruff_rules.py`. Update them together when supporting another version.

## Adding a Check

Before implementing, run the target tool to confirm how it resolves the setting and what goes wrong without it, since
defaults change between versions. Then take the following all steps:

1. Add the check as `checks/<check_id>.py`, with the hyphens of its `ID` replaced by underscores.
2. Register it in `Checks`. The order there is the order of the messages.
3. If it needs a new setting, read it through the layers above.
4. Test it in `tests/checks/test_<check_id>.py`, as described in "TOML for Tests" below.
5. Cover it in the E2E tests by the following all changes:
   - Add the setting that passes it to `tests/testresources/pyproject_success.toml`
   - Add the setting that it reports to `tests/testresources/pyproject_error.toml`
   - Add its message to `MESSAGE_ERROR` in `tests/expected_messages.py`
6. Document it in both of the following places of `README.md`:
   - The table of check IDs
   - The detailed sections

## TOML for Tests

Where to write TOML depends on what the test runs:

| What the test runs | Where to write TOML |
| --- | --- |
| Every check, or the CLI (E2E) | Independent files in `tests/testresources`, with many settings like a real project |
| One check that few settings decide | The `sections_py_project_toml` fixture, with only the settings that decide the result |
| One check that needs many settings to pass | A fixture with passing settings as the base, such as `line_length_py_project_toml`, with only the difference |

Some older unit tests still use files in `tests/testresources`. Move each to a fixture when changing its check.
