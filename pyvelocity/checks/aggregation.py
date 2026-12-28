# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements aggregation of checks."""

from collections.abc import Generator

from pyvelocity.checks import Check
from pyvelocity.checks import Result
from pyvelocity.checks.badges import Badges
from pyvelocity.checks.bandit_assert_in_tests import BanditAssertInTests
from pyvelocity.checks.classifiers import Classifiers
from pyvelocity.checks.coverage_type_checking import CoverageTypeChecking
from pyvelocity.checks.docformatter_black import DocformatterBlack
from pyvelocity.checks.docformatter_recursive import DocformatterRecursive
from pyvelocity.checks.flake8_black import Flake8Black
from pyvelocity.checks.flake8_import_sorting import Flake8ImportSorting
from pyvelocity.checks.keywords import Keywords
from pyvelocity.checks.legacy_setup_files import LegacySetupFiles
from pyvelocity.checks.line_length import LineLength
from pyvelocity.checks.mypy_strict import MypyStrict
from pyvelocity.checks.pytest_slow_marker import PytestSlowMarker
from pyvelocity.checks.readme import Readme
from pyvelocity.checks.requires_python import RequiresPython
from pyvelocity.checks.ruff_assert_in_tests import RuffAssertInTests
from pyvelocity.checks.ruff_complexity import RuffComplexity
from pyvelocity.checks.ruff_external import RuffExternal
from pyvelocity.checks.ruff_fixable_import_sorting import RuffFixableImportSorting
from pyvelocity.checks.ruff_force_single_line import RuffForceSingleLine
from pyvelocity.checks.ruff_migration import RuffMigration
from pyvelocity.checks.ruff_pydocstyle_convention import RuffPydocstyleConvention
from pyvelocity.checks.typed import Typed
from pyvelocity.checks.using_py_project_toml import UsingPyProjectToml
from pyvelocity.checks.zip_safe_false import ZipSafeFalse
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class Results:
    """Aggregation of Result."""

    def __init__(self, results: list[Result]) -> None:
        self.results = results

    @property
    def message(self) -> str:
        return "\n".join([result.labeled_message for result in self.results if result.message])

    @property
    def is_ok(self) -> bool:
        return all(result.is_ok for result in self.results)


class Checks:
    """Aggregation of Check."""

    def __init__(self, configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        check_classes: list[type[Check]] = [
            UsingPyProjectToml,
            LegacySetupFiles,
            LineLength,
            RuffMigration,
            RuffExternal,
            RuffComplexity,
            RuffPydocstyleConvention,
            RuffFixableImportSorting,
            DocformatterRecursive,
            DocformatterBlack,
            Flake8Black,
            RuffForceSingleLine,
            Flake8ImportSorting,
            RuffAssertInTests,
            BanditAssertInTests,
            MypyStrict,
            CoverageTypeChecking,
            PytestSlowMarker,
            Readme,
            RequiresPython,
            Classifiers,
            ZipSafeFalse,
            Typed,
            Keywords,
            Badges,
        ]
        self.checks = (
            check_class(configuration_files, configurations)
            for check_class in check_classes
            if check_class.ID not in configurations.pyvelocity.filter.value
        )

    def execute(self) -> Generator[Result, None, None]:
        return (check.execute() for check in self.checks)
