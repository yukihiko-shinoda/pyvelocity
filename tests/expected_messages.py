# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Expected messages shared by the E2E tests."""

# Messages that every check reports for pyproject_error.toml in testresources, in the order of Checks.
MESSAGE_ERROR = (
    "[line-length] Line length are not consistent.\n"
    "\tMost common = 119\n"
    "\tpyproject.toml tool.docformatter wrap-summaries = 118\n"
    "\tpyproject.toml tool.flake8 max-line-length = 100 (B950 in flake8-bugbear allows up to: 110)\n"
    "\tpyproject.toml tool.ruff line-length = 118\n"
    '[line-length] B950 in flake8-bugbear is not enabled. Enable it by adding "B9" to extend_select in [tool.flake8]\n'
    "[line-length] Pylint line-too-long is enabled although B950 in flake8-bugbear checks line length. "
    'Disable it by adding "line-too-long" to disable in [tool.pylint]\n'
    "[line-length] Ruff E501 is enabled although B950 in flake8-bugbear checks line length. "
    'Disable it by adding "E501" to ignore in [tool.ruff.lint]\n'
    "[line-length] Flake8 E501 is enabled although B950 in flake8-bugbear checks line length. "
    'Disable it by adding "E501" to extend_ignore in [tool.flake8]\n'
    "[ruff-migration] "
    "Ruff replaces isort, Black, autoflake, and pydocstyle. Migrate to Ruff, and remove: [tool.isort], "
    "[tool.black], [tool.autoflake], [tool.pydocstyle]\n"
    '[ruff-external] Ruff removes "# noqa" comments for Flake8 plugins as unused (RUF100) or unknown (RUF102). '
    'Keep them by adding "B043", "DUO", "H" to external in [tool.ruff.lint]\n'
    "[ruff-complexity] "
    'Ruff C901 in mccabe is not enabled. Enable it by adding "C90" to extend-select in [tool.ruff.lint], '
    "and set max-complexity in [tool.ruff.lint.mccabe] if needed\n"
    "[ruff-pydocstyle-convention] Ruff pydocstyle checks docstrings without a convention. "
    'Set convention in [tool.ruff.lint.pydocstyle], e.g. convention = "google"\n'
    "[ruff-fixable-import-sorting] "
    'Ruff reports unsorted imports (I001) but doesn\'t fix them. Include "I" in fixable, '
    "and remove it from unfixable, in [tool.ruff.lint]\n"
    "[docformatter-recursive] docformatter silently formats nothing when a directory is given. "
    "Set recursive = true in [tool.docformatter]\n"
    "[docformatter-black] "
    "docformatter undoes the docstring format of Black and Ruff. Set black = true in [tool.docformatter]\n"
    '[flake8-black] Flake8 reports code formatted by Black and Ruff. Ignore it by adding "E203", '
    '"E701" to extend_ignore in [tool.flake8]\n'
    "[ruff-force-single-line] Ruff combines imports into one line, which Flake8 H301 in hacking reports. "
    "Set force-single-line = true in [tool.ruff.lint.isort], "
    'or add "H301" to extend_ignore in [tool.flake8]\n'
    "[flake8-import-sorting] Flake8 H306 in hacking reports imports sorted by Ruff. "
    'Disable it by adding "H306" to extend_ignore in [tool.flake8]\n'
    '[ruff-assert-in-tests] Ruff S101 reports assert in tests. Ignore it by adding "tests/*" = ["S101"] to '
    "[tool.ruff.lint.per-file-ignores]\n"
    '[bandit-assert-in-tests] Bandit B101 reports assert in tests. Ignore it by setting skips = ["tests/*"] in '
    "[tool.bandit.assert_used]\n"
    "[mypy-strict] mypy strict mode is not enabled. Set strict = true in [tool.mypy]\n"
    "[coverage-type-checking] coverage counts if TYPE_CHECKING: blocks, which never run, "
    "since exclude_lines replaces its defaults. "
    "Use exclude_also instead of exclude_lines in [tool.coverage.report]\n"
    "[pytest-slow-marker] "
    'pytest marker slow is not registered, which marks tests to skip in a fast test loop. Add "slow: '
    'marks tests as slow" to markers in [tool.pytest.ini_options]\n'
    "[classifiers] Python version classifiers don't match requires-python '>=3.5': missing classifiers: "
    "Programming Language :: Python :: 3.10, Programming Language :: Python :: 3.11, "
    "Programming Language :: Python :: 3.12, Programming Language :: Python :: 3.13, "
    "Programming Language :: Python :: 3.14, Programming Language :: Python :: 3.15\n"
    "[badges] README.md file not found"
)
