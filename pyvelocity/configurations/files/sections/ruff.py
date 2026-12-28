# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements sections for Ruff."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import Any
from typing import ClassVar

from pyvelocity.configurations.files.sections import ConfigurationFileParameter
from pyvelocity.configurations.files.sections import Section
from pyvelocity.configurations.files.sections.factory import SectionFactory
from pyvelocity.configurations.files.sections.path_patterns import PathPattern
from pyvelocity.configurations.files.sections.ruff_rules import RUFF_DEFAULT_RULES
from pyvelocity.configurations.files.sections.ruff_rules import RUFF_PREVIEW_PLUGIN_RULES
from pyvelocity.configurations.files.sections.ruff_rules import RUFF_RULES_DISABLED_BY_CONVENTION
from pyvelocity.configurations.files.sections.rule_codes import RuleOptions
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.files.sections.rule_codes import split_codes

if TYPE_CHECKING:  # pragma: no cover
    from collections.abc import Mapping

    from pyvelocity.configurations.files.py_project_toml import PyProjectToml


@dataclass
class RuffTopLevel(Section):
    """Options of `[tool.ruff]` shared by the linter and the formatter."""

    # Read as a section, unlike the linter options, since the line-length check reports where line-length is set.
    NAME: ClassVar[str] = "ruff"
    LIST_PARAMETER_NAME: ClassVar[list[str]] = ["line-length"]
    line_length: ConfigurationFileParameter[int | None]


class RuffLint:
    """Options of Ruff's linter, each looked up by name in the `[tool.ruff]` table.

    Ruff reads the linter options from `[tool.ruff.lint]`, and still accepts their deprecated forms placed directly in
    `[tool.ruff]`. To read another option, add an attribute resolving it with `get`.
    """

    DEFAULT_SELECT: ClassVar[tuple[str, ...]] = RUFF_DEFAULT_RULES
    DEFAULT_FIXABLE: ClassVar[tuple[str, ...]] = (RuleSelection.SELECTOR_ALL,)
    UNUSED_NOQA: ClassVar[str] = "RUF100"
    UNKNOWN_RULE_IN_NOQA: ClassVar[str] = "RUF102"
    UNSORTED_IMPORTS: ClassVar[str] = "I001"
    ASSERT: ClassVar[str] = "S101"

    def __init__(self, config: Mapping[str, Any]) -> None:
        self.config = config
        options = RuleOptions(
            self.get("select"),
            self.get("extend-select"),
            self.get("ignore"),
            self.get("extend-ignore"),
        )
        self.rule_selection = options.to_selection(self.DEFAULT_SELECT)
        # Ruff resolves which rules `--fix` fixes in the same way as which rules it runs.
        fix_options = RuleOptions(
            self.get("fixable"),
            self.get("extend-fixable"),
            self.get("unfixable"),
            self.get("extend-unfixable"),
        )
        self.fix_selection = fix_options.to_selection(self.DEFAULT_FIXABLE)
        # Rule codes unsupported by Ruff whose suppression comments Ruff keeps.
        self.external = split_codes(self.get("external"))
        # `preview` in `[tool.ruff]` isn't deprecated but applies to the formatter as well.
        self.preview = self.get("preview") is True
        self.convention = self.get_table("pydocstyle").get("convention")
        self.forces_single_line = self.get_table("isort").get("force-single-line") is True

    @property
    def sorts_imports(self) -> bool:
        return self.enables(self.UNSORTED_IMPORTS)

    def enables(self, code: str) -> bool:
        return self.rule_selection.is_enabled(code)

    def removes_noqa_of(self, code: str) -> bool:
        """Return whether Ruff's fixes remove `# noqa` comments of the code of a Flake8 plugin, unless kept.

        Ruff reports such a comment with RUF102 as unknown when it doesn't implement the rule, or with RUF100 as unused
        when it implements the rule only in preview and doesn't run it.
        """
        if code not in RUFF_PREVIEW_PLUGIN_RULES:
            return self.enables(self.UNKNOWN_RULE_IN_NOQA)
        # Ruff uses the comment itself once it runs the rule in preview.
        runs_rule = self.preview and self.enables(code)
        return not runs_rule and self.enables(self.UNUSED_NOQA)

    def keeps_noqa_of(self, code: str) -> bool:
        # `external` lists code prefixes, the same as `select`.
        return RuleSelection.specificity(self.external, code) > RuleSelection.NOT_MATCHED

    def lacks_convention(self) -> bool:
        """Return whether pydocstyle rules that a docstring convention would disable run without any convention."""
        if self.convention is not None:
            return False
        return any(self.enables(code) for code in RUFF_RULES_DISABLED_BY_CONVENTION)

    def leaves_imports_unsorted(self) -> bool:
        """Return whether Ruff reports unsorted imports but its `--fix` doesn't sort them."""
        return self.sorts_imports and not self.fix_selection.is_enabled(self.UNSORTED_IMPORTS)

    def sorts_imports_only_by_unsafe_fixes(self) -> bool:
        """Return whether Ruff reports unsorted imports but its `--fix` needs `--unsafe-fixes` to sort them."""
        return self.sorts_imports and not self.applies_safe_fix_of(self.UNSORTED_IMPORTS)

    def applies_safe_fix_of(self, code: str) -> bool:
        """Return whether `--fix` applies the fix, which Ruff regards as safe by default, without `--unsafe-fixes`."""
        # This option is the same as always giving `--unsafe-fixes`.
        if self.get("unsafe-fixes") is True:
            return True
        # Ruff resolves which fixes are safe in the same way as which rules it runs.
        safe_fix_selection = RuleSelection(
            split_codes(self.get("extend-safe-fixes")),
            split_codes(self.get("extend-unsafe-fixes")),
            (RuleSelection.SELECTOR_ALL,),
        )
        return safe_fix_selection.is_enabled(code)

    def reports_assert_in_tests(self) -> bool:
        """Return whether Ruff reports `assert` in test files."""
        return self.enables(self.ASSERT) and not self.excludes_tests() and not self.ignores_in_tests(self.ASSERT)

    def excludes_tests(self) -> bool:
        # `exclude` in `[tool.ruff.lint]` and the one in `[tool.ruff]` are different options, and both apply.
        lint_exclude = self.get_table("lint").get("exclude", [])
        patterns = [*lint_exclude, *self.config.get("exclude", []), *self.config.get("extend-exclude", [])]
        return any(PathPattern(pattern).names_tests for pattern in patterns)

    def ignores_in_tests(self, code: str) -> bool:
        """Return whether Ruff ignores the rule in test files by `per-file-ignores`."""
        per_file_ignores = [
            *self.get_table("per-file-ignores").items(),
            *self.get_table("extend-per-file-ignores").items(),
        ]
        return any(
            PathPattern(pattern).matches_test_files()
            and RuleSelection.specificity(split_codes(codes), code) > RuleSelection.NOT_MATCHED
            for pattern, codes in per_file_ignores
        )

    def get_table(self, name: str) -> dict[str, Any]:
        """Return the table of options of a plugin, such as isort, or an empty one when it isn't set."""
        table = self.get(name)
        return table if isinstance(table, dict) else {}

    def get(self, name: str) -> object:
        """Return the option in `[tool.ruff.lint]`, falling back to the one in `[tool.ruff]`, spelled either way."""
        lint = self.config.get("lint")
        for table in (lint if isinstance(lint, dict) else {}, self.config):
            for key in (name, name.replace("-", "_")):
                if key in table:
                    return table[key]
        return None


@dataclass
class Ruff:
    """Node of Ruff."""

    NAME: ClassVar[str] = "ruff"
    top_level: RuffTopLevel
    lint: RuffLint


class PyProjectTomlRuffFactory:
    """Factory for Ruff node."""

    @staticmethod
    def create(py_project_toml: PyProjectToml, node: str, tool: dict[str, dict[str, Any] | None]) -> Ruff | None:
        config = tool.get(Ruff.NAME)
        if config is None:
            return None
        return Ruff(
            top_level=SectionFactory(py_project_toml, node, RuffTopLevel, config).create_section(),
            lint=RuffLint(config),
        )
