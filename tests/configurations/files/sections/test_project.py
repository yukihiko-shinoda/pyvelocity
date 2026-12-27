# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for project section."""

import pytest

from pyvelocity.configurations.files.sections.project import RequiresPythonAnalyzer


class TestRequiresPythonAnalyzer:
    """Test for RequiresPythonAnalyzer."""

    @staticmethod
    @pytest.mark.parametrize(
        ("requires_python", "expected"),
        [
            (">=3.10", {"3.10", "3.11", "3.12", "3.13", "3.14", "3.15"}),
            (">=3.8,<3.12", {"3.8", "3.9", "3.10", "3.11"}),
            (">=3.5", {"3.5", "3.6", "3.7", "3.8", "3.9", "3.10", "3.11", "3.12", "3.13", "3.14", "3.15"}),
            (">=2.7,!=3.0.*,!=3.1.*,!=3.2.*,<3.5", {"2.7", "3.3", "3.4"}),
            (">=3.10,!=3.12.*", {"3.10", "3.11", "3.13", "3.14", "3.15"}),
            (">=3.10,<=3.13", {"3.10", "3.11", "3.12", "3.13"}),
            ("~=3.11", {"3.11", "3.12", "3.13", "3.14", "3.15"}),
            ("~=3.11.0", {"3.11"}),
            ("==3.12.*", {"3.12"}),
            (" >= 3.14 ", {"3.14", "3.15"}),
            # Unparsable specifications
            ("3.10", set()),
            ("invalid", set()),
            (">=invalid", set()),
        ],
    )
    def test_list_supported_versions(requires_python: str, expected: set[str]) -> None:
        """Test that the versions up to the latest one are listed for each form of the specification."""
        assert RequiresPythonAnalyzer(requires_python).list_supported_versions() == expected

    @staticmethod
    @pytest.mark.parametrize(
        ("version", "requires_python", "expected"),
        [
            # Minimum version (>=)
            ("3.10", ">=3.8", True),
            ("3.8", ">=3.8", True),
            ("3.7", ">=3.8", False),
            ("3.11", ">=3.8", True),
            # Version range (>=,<)
            ("3.10", ">=3.8,<3.12", True),
            ("3.8", ">=3.8,<3.12", True),
            ("3.11", ">=3.8,<3.12", True),
            ("3.12", ">=3.8,<3.12", False),
            ("3.7", ">=3.8,<3.12", False),
            # Compatible release (~=)
            ("3.11", "~=3.11", True),
            ("3.10", "~=3.11", False),
            ("3.12", "~=3.11", True),
            ("4.0", "~=3.11", False),
            ("3.11", "~=3.11.0", True),
            ("3.12", "~=3.11.0", False),
            # Exact version (==)
            ("3.12", "==3.12.*", True),
            ("3.13", "==3.12.*", False),
            # Exclusion (!=)
            ("3.12", ">=3.10,!=3.12.*", False),
            ("3.13", ">=3.10,!=3.12.*", True),
            # Only some micro versions are allowed
            ("3.12", "<=3.12", True),
            ("3.13", "<=3.12", False),
            ("3.10", ">3.10", True),
            ("3.10", ">=3.10.1", True),
            ("3.12", ">=3.10,!=3.12.0", True),
            # Unparsable specifications
            ("3.10", "3.10", False),
            ("3.10", "invalid-spec", False),
            ("3.10", ">=invalid", False),
            ("3.10", ">=3.8,<invalid", False),
            ("3.10", "~=invalid", False),
        ],
    )
    def test_supports(version: str, requires_python: str, *, expected: bool) -> None:
        """Test whether each form of the specification allows the version."""
        assert RequiresPythonAnalyzer(requires_python).supports(version) is expected
