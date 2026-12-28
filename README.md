# pyvelocity

[![Test](https://github.com/yukihiko-shinoda/pyvelocity/workflows/Test/badge.svg)](https://github.com/yukihiko-shinoda/pyvelocity/actions?query=workflow%3ATest)
[![CodeQL](https://github.com/yukihiko-shinoda/pyvelocity/actions/workflows/github-code-scanning/codeql/badge.svg)](https://github.com/yukihiko-shinoda/pyvelocity/actions/workflows/github-code-scanning/codeql)
[![Code Coverage](https://qlty.sh/gh/yukihiko-shinoda/projects/pyvelocity/coverage.svg)](https://qlty.sh/gh/yukihiko-shinoda/projects/pyvelocity)
[![Maintainability](https://qlty.sh/gh/yukihiko-shinoda/projects/pyvelocity/maintainability.svg)](https://qlty.sh/gh/yukihiko-shinoda/projects/pyvelocity)
[![Dependabot](https://flat.badgen.net/github/dependabot/yukihiko-shinoda/pyvelocity?icon=dependabot)](https://github.com/yukihiko-shinoda/pyvelocity/security/dependabot)
[![Python versions](https://img.shields.io/pypi/pyversions/pyvelocity.svg)](https://pypi.org/project/pyvelocity)
[![X URL](https://img.shields.io/twitter/url?style=social&url=https%3A%2F%2Fgithub.com%2Fyukihiko-shinoda%2Fpyvelocity)](https://x.com/intent/post?text=PyVelocity&url=https%3A%2F%2Fpypi.org%2Fproject%2Fpyvelocity%2F&hashtags=python)

Automates task to check configurations about Python project to follow best practices to increase development velocity.

## Advantage

Each development tool validates only its own settings, so conflicting or missing settings stay unnoticed while the
tools keep running. pyvelocity finds them by one command, and has the following all advantages:

- Finds conflicts between tools
- Finds missing settings
- Tells how to fix each problem
- Adapts to your project

### Finds conflicts between tools

pyvelocity compares the settings of different tools with each other, which no single tool does. For example, it
reports the following conflicts:

| Conflict | Damage |
| --- | --- |
| Flake8 enables E203, although Ruff formats code | Flake8 reports code that `ruff format` formatted |
| Ruff enables RUF102 without `external` for Flake8 plugins | `ruff check --fix` removes `# noqa` comments that the plugins need |

### Finds missing settings

pyvelocity also reports settings whose absence costs you, even though the tool itself shows no warning. For example:

| Missing setting | Damage |
| --- | --- |
| `recursive = true` for docformatter | `docformatter --in-place src` silently formats nothing |
| `strict = true` for mypy | Functions without type hints pass unchecked |

### Tells how to fix each problem

Most messages name the setting to change and its section in `pyproject.toml`, so you can fix the problem without
searching the documentation of each tool:

```console
[docformatter-recursive] docformatter silently formats nothing when a directory is given. Set recursive = true in [tool.docformatter]
```

### Adapts to your project

Most checks of a tool apply only when `pyproject.toml` has its section, so you don't need to adopt every tool. When a
check doesn't suit your project, you can [turn it off](#ignore-specific-check).

## Quickstart

### 1. Install

Add pyvelocity to the development dependencies of your project:

```console
uv add --dev pyvelocity
```

Or install it by pip:

```console
pip install pyvelocity
```

### 2. Run command

Run the following command in your project directory (where `pyproject.toml` exists):

```console
uv run pyvelocity
```

When you installed it by pip, run `pyvelocity` instead. It only reads files, and never changes your project.

### 3. Fix the reported settings

For example, when `pyproject.toml` has the following sections:

```toml
[tool.docformatter]
wrap-summaries = 119

[tool.black]
line-length = 119
```

pyvelocity reports the following messages, among others, and exits with the status code 3:

```console
[ruff-migration] Ruff replaces isort, Black, autoflake, and pydocstyle. Migrate to Ruff, and remove: [tool.black]
[docformatter-recursive] docformatter silently formats nothing when a directory is given. Set recursive = true in [tool.docformatter]
[docformatter-black] docformatter undoes the docstring format of Black and Ruff. Set black = true in [tool.docformatter]
Error: Looks there are some of improvements.
```

Once all checks pass, it displays the following message and exits with the status code 0:

```console
Looks high velocity! ⚡️ 🚄 ✨
```

**Note**: This package is Beta, and may not keep backward compatibility. A new version may also add checks, so updating
it tells you new best practices. If you can't follow them right away, [ignore the checks](#ignore-specific-check) or
keep the current version until you can.

<!-- markdownlint-disable no-trailing-punctuation -->
## How do I...
<!-- markdownlint-enable no-trailing-punctuation -->

### Ignore specific check?

Add the ID of the check to `filter` in `pyproject.toml`. For example, to ignore the `line-length` and `typed` checks:

```toml
[tool.pyvelocity]
filter = [
  "line-length",
  "typed"
]
```

Each message starts with the ID of the check that reported it. For example, the ID of the following message is
`docformatter-recursive`:

```console
[docformatter-recursive] docformatter silently formats nothing when a directory is given. Set recursive = true in [tool.docformatter]
```

For all IDs, see [Check IDs](#check-ids).

### Use it for a project not published to PyPI?

Ignore the checks about publishing a package, so that only the checks about development remain:

```toml
[tool.pyvelocity]
filter = [
  "badges",
  "classifiers",
  "keywords",
  "readme",
  "typed",
  "zip-safe-false"
]
```

### Run it in CI?

Run `pyvelocity` as a step, which fails when any check fails, since the status code is not 0. For example, in GitHub
Actions with uv set up:

```yaml
- run: uv run pyvelocity
```

Since uv locks the version in `uv.lock`, new checks appear only when you update dependencies.

### Use settings of Flake8 in `setup.cfg`?

Move them to `[tool.flake8]` in `pyproject.toml`, since pyvelocity reads settings of tools only from there. Then
install [Flake8-pyproject](https://pypi.org/project/Flake8-pyproject/), so that Flake8 reads them as well.

## API

### Command

`pyvelocity` takes no arguments, and checks the project in the current directory. Its status code is either of the
following:

| Status code | Meaning |
| --- | --- |
| 0 | All checks passed |
| 3 | Any check failed |

### Configuration

pyvelocity reads the following option from `[tool.pyvelocity]` in `pyproject.toml`:

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `filter` | List of strings | `[]` | IDs of the checks to ignore |

### Check IDs

| ID | What it ensures |
| --- | --- |
| [`line-length`](#line-length) | Line length settings are consistent, and only B950 of flake8-bugbear checks line length |
| [`ruff-migration`](#ruff-migration) | isort, Black, autoflake, and pydocstyle are migrated to Ruff |
| [`ruff-external`](#ruff-external) | Ruff keeps `# noqa` comments for Flake8 plugins |
| [`ruff-complexity`](#ruff-complexity) | Ruff checks the complexity of functions |
| [`ruff-pydocstyle-convention`](#ruff-pydocstyle-convention) | Ruff checks docstrings by a convention |
| [`ruff-fixable-import-sorting`](#ruff-fixable-import-sorting) | `ruff check --fix` sorts imports |
| [`docformatter-recursive`](#docformatter-recursive) | docformatter formats files in directories |
| [`docformatter-black`](#docformatter-black) | docformatter is compatible with Black and Ruff |
| [`flake8-black`](#flake8-black) | Flake8 is compatible with Black and Ruff |
| [`ruff-force-single-line`](#ruff-force-single-line) | Ruff imports one name per line when H301 of hacking requires it |
| [`flake8-import-sorting`](#flake8-import-sorting) | Flake8 leaves import sorting to Ruff |
| [`ruff-assert-in-tests`](#ruff-assert-in-tests) | Ruff allows `assert` in tests |
| [`bandit-assert-in-tests`](#bandit-assert-in-tests) | Bandit allows `assert` in tests |
| [`mypy-strict`](#mypy-strict) | mypy runs in strict mode |
| [`coverage-type-checking`](#coverage-type-checking) | coverage excludes `if TYPE_CHECKING:` blocks |
| [`pytest-slow-marker`](#pytest-slow-marker) | The `slow` marker of pytest is registered |
| [`using-py-project-toml`](#using-py-project-toml) | `pyproject.toml` exists |
| [`legacy-setup-files`](#legacy-setup-files) | Neither `setup.py` nor `setup.cfg` exists |
| [`classifiers`](#classifiers) | Python version classifiers match `requires-python` |
| [`requires-python`](#requires-python) | `requires-python` supports the latest Python |
| [`readme`](#readme) | `readme` is `"README.md"` |
| [`keywords`](#keywords) | At least one keyword is defined |
| [`badges`](#badges) | `README.md` has the recommended badges |
| [`zip-safe-false`](#zip-safe-false) | `zip-safe = false` is set for setuptools |
| [`typed`](#typed) | The package declares that it is typed |

### Core Configuration Checks

#### `line-length`

Ensures consistent line length settings across the following all tools. It compares only the tools whose sections are in
`pyproject.toml`:

- **docformatter**: `wrap-descriptions` and `wrap-summaries`
- **flake8**: `max-line-length`
- **Ruff**: `line-length`
- **Pylint**: `format.max-line-length`
  - Skipped when `line-too-long` is disabled in `[tool.pylint]` (e.g. when flake8-bugbear's B950 checks line length instead)

When `pyproject.toml` has a `[tool.flake8]` section, this check expects flake8-bugbear's B950 to check line length, so
it also reports any of the following settings:

- B950 is not enabled by `select` or `extend_select` in `[tool.flake8]` (e.g. `extend_select = ["B9"]`)
- `line-too-long` is not disabled in `[tool.pylint]`, which duplicates B950
- Ruff checks E501, which duplicates B950 (Ruff's default selection doesn't include E501, so this applies only when
  `select` or `extend-select` in `[tool.ruff.lint]` enables it, e.g. `select = ["ALL"]`, without `ignore = ["E501"]`)
- Flake8 checks E501, which duplicates B950 (Flake8 checks E501 by default, so `extend_ignore = ["E501"]` in
  `[tool.flake8]` is needed)

Regardless of Flake8, it reports `format.max-line-length` in `[tool.pylint]` when `line-too-long` is disabled, which
leaves it unused.

#### `ruff-migration`

Ensures that the following all tools are migrated to Ruff, which has fully replaced them. Using them together with
Ruff doubles settings to maintain, and lets their results conflict:

- isort
- Black
- autoflake
- pydocstyle

This check reports each of their sections left in `pyproject.toml`, such as `[tool.black]`. To migrate, remove
the sections, and run the following all commands of Ruff instead:

| Tool | Ruff's command |
| --- | --- |
| isort | `ruff check --fix` with I001 enabled, as it is by default |
| Black | `ruff format` |
| autoflake | `ruff check --fix` with F401 enabled, as it is by default |
| autoflake with `--remove-unused-variables` | `ruff check --fix --unsafe-fixes` with F841 enabled, as it is by default |
| pydocstyle | `ruff check` with `D` enabled by `extend-select`, and `convention` set in `[tool.ruff.lint.pydocstyle]` |

#### `ruff-external`

Ensures that Ruff keeps the `# noqa` comments for rules that only Flake8 plugins check. Ruff removes such comments
by the fixes of the following rules, unless their codes are listed in `external` in `[tool.ruff.lint]`:

| Rule | Comments it removes |
| --- | --- |
| RUF100 | `# noqa` of rules that Ruff implements only in preview, unless Ruff runs them with `preview = true` |
| RUF102 | `# noqa` of rules that Ruff doesn't implement |

This check applies only when `pyproject.toml` has a `[tool.flake8]` section. Then it reports each of the following
all codes missing from `external`, when Flake8 doesn't ignore it and the rule above for it is enabled in Ruff (e.g. by
`select = ["ALL"]`; Ruff enables RUF100 by default, but not RUF102):

| Code | Plugin | Ruff's rule removing it | Note |
| --- | --- | --- | --- |
| `B043` | flake8-bugbear | RUF100 | |
| `B901`, `B903`, `B909` | flake8-bugbear | RUF100 | Only when B9 is enabled by `select` or `extend_select` in `[tool.flake8]` |
| `B950` | flake8-bugbear | RUF102 | Only when B9 is enabled by `select` or `extend_select` in `[tool.flake8]` |
| `DUO` | dlint | RUF102 | |
| `H` | Openstack/hacking | RUF102 | |

Which rules are in preview, and which rules Ruff enables by default, follow Ruff 0.17.8.

#### `ruff-complexity`

Ensures that Ruff checks the complexity of functions by C901 (mccabe), which prompts splitting complex functions
early. Ruff doesn't enable C901 by default, so add `"C90"` to `extend-select` in `[tool.ruff.lint]` (or use
`select = ["ALL"]`). This check applies only when `pyproject.toml` has a `[tool.ruff]` section, and leaves
`max-complexity` in `[tool.ruff.lint.mccabe]` to the project, since the right value differs per project.

#### `ruff-pydocstyle-convention`

Ensures that Ruff checks docstrings by a convention, such as `convention = "google"` in
`[tool.ruff.lint.pydocstyle]`, which keeps docstring style uniform. Without a convention, Ruff runs pydocstyle rules
of different docstring styles together. This check applies only when `pyproject.toml` has a `[tool.ruff]` section and
Ruff enables any pydocstyle rule that a convention would disable (e.g. by `select = ["ALL"]`), and leaves which
convention to use to the project. Which rules a convention disables follows Ruff 0.17.8.

#### `ruff-fixable-import-sorting`

Ensures that `ruff check --fix` sorts imports (I001) when Ruff reports unsorted ones, which removes manual import
reordering. Ruff sorts them by default, so this check reports only when `[tool.ruff.lint]` has any of the following
settings:

- `fixable` leaves out `"I"`
- `unfixable` contains `"I"`
- `extend-unsafe-fixes` contains `"I"`, since Ruff then sorts imports only with `--unsafe-fixes`

The last one isn't reported when `unsafe-fixes = true` is set in `[tool.ruff]`. This check applies only when
`pyproject.toml` has a `[tool.ruff]` section and Ruff enables I001, as it does by default.

#### `docformatter-recursive`

Ensures that `recursive = true` is set in `[tool.docformatter]`. Without it, docformatter silently formats nothing
when a directory is given, such as `docformatter --in-place src`. This check applies only when `pyproject.toml` has a
`[tool.docformatter]` section.

#### `docformatter-black`

Ensures that `black = true` is set in `[tool.docformatter]`. Without it, docformatter undoes the docstring format of
Black and Ruff, such as the space they add before a docstring that starts with a double quote. This check applies only
when `pyproject.toml` has a `[tool.docformatter]` section and either of the following sections:

- `[tool.black]`
- `[tool.ruff]`

#### `flake8-black`

Ensures that Flake8 ignores the following all rules, which report code formatted by Black and Ruff:

| Rule | Code it reports |
| --- | --- |
| E203 | Whitespace before `:` in a slice, such as `ham[lower + 1 :]` |
| E701 | A class with a dummy implementation on one line, such as `class E(Exception): ...` |
| E704 | A function with a dummy implementation on one line, such as `def f(self) -> int: ...` |
| W503 | A line break before a binary operator, such as `+` or `and` |

Add the reported ones to `extend_ignore` in `[tool.flake8]`. Flake8 ignores E704 and W503 by default, so this check
reports them only when either of the following settings overrides the default:

- `ignore`, which replaces the rules ignored by default. Use `extend_ignore` instead to keep them
- `select` or `extend_select` with a prefix of the rule, such as `"E"`

This check applies only when `pyproject.toml` has a `[tool.flake8]` section and either of the following sections:

- `[tool.black]`
- `[tool.ruff]`

#### `ruff-force-single-line`

Ensures that Ruff imports one name per line by `force-single-line = true` in `[tool.ruff.lint.isort]`, when H301 in
Openstack/hacking, a Flake8 plugin, requires it. Without it, Ruff's import sorting (I001) combines imports from the
same module into one line, which H301 reports. To allow multiple names per line instead, add `"H301"` to
`extend_ignore` in `[tool.flake8]`.

This check applies only when `pyproject.toml` satisfies the following all conditions:

- It has a `[tool.ruff]` section, and Ruff enables I001, as it does by default
- It has a `[tool.flake8]` section, and Flake8 doesn't ignore H301

pyvelocity doesn't detect whether hacking is installed, so add `"H301"` to `extend_ignore`, or this check to `filter`,
when your project doesn't use it.

#### `flake8-import-sorting`

Ensures that Flake8 leaves import sorting to Ruff by ignoring H306 (imports in alphabetical order) in
Openstack/hacking, a Flake8 plugin. H306 sorts imports in a different order from Ruff's import sorting (I001), so it
reports imports that Ruff sorted. Add `"H306"` to `extend_ignore` in `[tool.flake8]`.

This check applies under the same conditions as `ruff-force-single-line`, with H306 instead of H301.

#### `ruff-assert-in-tests`

Ensures that Ruff doesn't report `assert` in tests by S101, since pytest is built on `assert`. Add the following to
`pyproject.toml`:

```toml
[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]
```

This check applies only when `pyproject.toml` has a `[tool.ruff]` section and Ruff enables S101 (e.g. by
`select = ["ALL"]`). It accepts any pattern containing `test` that matches files, such as `**/test_*.py`, and also
passes when `exclude` or `extend-exclude` leaves out tests.

#### `bandit-assert-in-tests`

Ensures that Bandit doesn't report `assert` in tests by B101, for the same reason as `ruff-assert-in-tests`. Add the
following to `pyproject.toml`:

```toml
[tool.bandit.assert_used]
skips = ["tests/*"]
```

This check applies only when `pyproject.toml` has a `[tool.bandit]` section. It accepts any pattern containing `test`
that matches paths of files, such as `*/test_*.py`, and also passes in any of the following cases:

- `exclude_dirs` leaves out tests
- `skips` in `[tool.bandit]` contains B101
- `tests` in `[tool.bandit]`, which lists the checks to run, doesn't contain B101

#### `mypy-strict`

Ensures that `strict = true` is set in `[tool.mypy]`, which catches type bugs before the codebase grows. This check
applies only when `pyproject.toml` has a `[tool.mypy]` section.

#### `coverage-type-checking`

Ensures that coverage excludes `if TYPE_CHECKING:` blocks, which never run. coverage excludes them by default since
version 7.10.0, but `exclude_lines` in `[tool.coverage.report]` replaces the default. This check reports only when
`exclude_lines` is set and neither it nor `exclude_also` matches `if TYPE_CHECKING:`. Use `exclude_also`, which keeps
the default, instead of `exclude_lines`.

#### `pytest-slow-marker`

Ensures that the `slow` marker is registered in `markers` in `[tool.pytest.ini_options]` (or `[tool.pytest]`), such as
`markers = ["slow: marks tests as slow"]`. Marking slow tests by it enables a fast test loop by
`pytest -m "not slow"`. This check applies only when `pyproject.toml` has either of these sections.

#### `using-py-project-toml`

Verifies that your project uses `pyproject.toml` for configuration instead of legacy files.

#### `legacy-setup-files`

Ensures that neither `setup.py` nor `setup.cfg` files are present in the project. These legacy configuration files should be replaced with `pyproject.toml` for modern Python packaging.

pyvelocity reads tool settings only from `pyproject.toml`. When `setup.cfg` has a `[flake8]` section, the warning also suggests moving it to `[tool.flake8]` in `pyproject.toml` and installing [Flake8-pyproject](https://pypi.org/project/Flake8-pyproject/), since Flake8 itself doesn't read `pyproject.toml`. Otherwise, the checks about Flake8, such as `line-length`, can't see your settings.

### Project Metadata Checks

#### `classifiers`

Validates that Python version classifiers in `pyproject.toml` are consistent with the `requires-python` field. For example, if `requires-python = ">=3.9"`, the classifiers should include all supported Python versions from 3.9 to the latest available.

#### `requires-python`

Ensures that the `requires-python` field supports the latest stable Python version to encourage adoption of newer Python features and improvements.

#### `readme`

Checks that the `readme` field is properly configured as `"README.md"` in the `[project]` section of `pyproject.toml`.

#### `keywords`

Ensures that at least one keyword is defined in the `[project]` section of `pyproject.toml`. Keywords help improve package discoverability on PyPI and other package indexes.

#### `badges`

Ensures that `README.md` has the following all badges, each written as a Markdown image linked to its page:

| Badge | Service |
| --- | --- |
| Test | GitHub Actions (`Test` workflow) |
| CodeQL | GitHub code scanning |
| Code Coverage | Qlty |
| Maintainability | Qlty |
| Dependabot | GitHub Dependabot |
| Python versions | PyPI (via Shields.io) |
| Social | X (via Shields.io) |

The CodeQL badge can be in either of the following forms, depending on how code scanning is set up:

- **Advanced setup**: the badge of the `CodeQL` workflow in the repository
  (`https://github.com/<user>/<repository>/workflows/CodeQL/badge.svg`)
- **Default setup**: the badge of the workflow GitHub provides
  (`https://github.com/<user>/<repository>/actions/workflows/github-code-scanning/codeql/badge.svg`)

### Package Configuration Checks

#### `zip-safe-false`

Verifies that `zip-safe = false` is set in the `[tool.setuptools]` section to prevent issues with modern Python packaging.

#### `typed`

Ensures proper type hint configuration for typed packages:

- Validates that `tool.setuptools.package-data` includes `"*" = ["py.typed"]`
- Checks for the presence of `py.typed` files in package directories
- Requires the `"Typing :: Typed"` classifier in project metadata

This check helps ensure your package properly declares itself as typed for better IDE support and type checking.

## Credits

This package was created with [Cookiecutter] and the [yukihiko-shinoda/cookiecutter-pypackage] project template.

[Cookiecutter]: https://github.com/audreyr/cookiecutter
[yukihiko-shinoda/cookiecutter-pypackage]: https://github.com/yukihiko-shinoda/cookiecutter-pypackage
