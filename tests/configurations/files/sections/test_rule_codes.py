# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for rule_codes module."""

import pytest

from pyvelocity.configurations.files.sections.rule_codes import RuleOptions
from pyvelocity.configurations.files.sections.rule_codes import RuleSelection
from pyvelocity.configurations.files.sections.rule_codes import split_codes


class TestSplitCodes:
    """Test for split_codes."""

    @staticmethod
    @pytest.mark.parametrize(
        ("value", "expected"),
        [
            (None, []),
            (["E501", " b9 "], ["E501", "B9"]),
            ("E,F, w ,", ["E", "F", "W"]),
        ],
    )
    def test_split(value: object, expected: list[str]) -> None:
        """Tests that a list or a comma-separated string is split into uppercase codes without empty ones."""
        assert split_codes(value) == expected


class TestRuleSelection:
    """Test for RuleSelection."""

    @staticmethod
    @pytest.mark.parametrize(
        ("select", "ignore", "expected"),
        [
            # Ruff's default selection doesn't match E501.
            (["E4", "E7", "E9", "F"], [], False),
            (["E"], [], True),
            (["E"], ["E501"], False),
            # The longer prefix wins.
            (["E501"], ["E"], True),
            (["E5"], ["E50"], False),
            # The ignore side wins a tie.
            (["E501"], ["E501"], False),
            (["ALL"], [], True),
            (["ALL"], ["E"], False),
            (["E"], ["ALL"], True),
            (["ALL"], ["ALL"], False),
            ([], [], False),
        ],
    )
    def test_is_enabled(select: list[str], ignore: list[str], *, expected: bool) -> None:
        """Tests that the longest matching prefix decides, with the ignore side winning a tie."""
        assert RuleSelection(select, ignore).is_enabled("E501") == expected


class TestRuleOptions:
    """Test for RuleOptions."""

    @staticmethod
    @pytest.mark.parametrize(
        ("options", "expected"),
        [
            # The default selection applies when `select` is not set, and is kept when only extended.
            (RuleOptions(None, None, None, None), False),
            (RuleOptions(None, ["E5"], None, None), True),
            # `select` replaces the default selection.
            (RuleOptions(["F"], None, None, None), False),
            (RuleOptions("E,F", None, None, "e501"), False),
            (RuleOptions(["ALL"], None, ["E"], ["W"]), False),
        ],
    )
    def test_to_selection(options: RuleOptions, *, expected: bool) -> None:
        """Tests that select and ignore are each combined with their extend- counterparts."""
        assert options.to_selection(["E4", "E7", "E9", "F"]).is_enabled("E501") == expected

    @staticmethod
    @pytest.mark.parametrize(
        ("options", "expected"),
        [
            (RuleOptions(None, None, None, None), True),
            # Any ignored prefix disables a rule selected only by default, however short it is.
            (RuleOptions(None, None, ["I"], None), False),
            (RuleOptions(None, None, None, ["ALL"]), False),
            (RuleOptions(None, ["C90"], ["I"], None), False),
            # A longer prefix selected explicitly wins.
            (RuleOptions(["I001"], None, ["I"], None), True),
            (RuleOptions(None, ["I001"], ["I"], None), True),
        ],
    )
    def test_to_selection_of_default_rule(options: RuleOptions, *, expected: bool) -> None:
        """Tests that a rule selected by default is resolved as Ruff 0.17.8 does."""
        assert options.to_selection(["F401", "I001"]).is_enabled("I001") == expected
