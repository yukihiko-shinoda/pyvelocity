# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Implements resolution of rule codes selected and ignored by linters such as Ruff and Flake8."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from typing import ClassVar

if TYPE_CHECKING:
    from collections.abc import Iterable


def split_codes(value: object) -> list[str]:
    """Split a list or a comma-separated string of rule codes into uppercase codes, dropping empty ones."""
    if value is None:
        return []
    items = value if isinstance(value, list) else str(value).split(",")
    codes = (str(item).strip().upper() for item in items)
    return [code for code in codes if code]


class RuleSelection:
    """Rule codes selected and ignored by a linter.

    Both Ruff and Flake8 select rules by code prefix and resolve a rule matched by both sides by specificity: the
    longest matching prefix wins, and the ignore side wins a tie. `ALL` matches every rule with the lowest
    specificity. Rules selected only by default are resolved as if by `ALL`, so any ignored prefix disables them.
    """

    SELECTOR_ALL: ClassVar[str] = "ALL"
    NOT_MATCHED: ClassVar[int] = -1

    def __init__(self, select: Iterable[str], ignore: Iterable[str], default: Iterable[str] = ()) -> None:
        self.select = list(select)
        self.ignore = list(ignore)
        self.default = list(default)

    def is_enabled(self, code: str) -> bool:
        # A code matched by neither side has -1 on both sides, so it is not enabled either.
        return self.select_specificity(code) > self.specificity(self.ignore, code)

    def select_specificity(self, code: str) -> int:
        """Return the specificity of the explicit selection, or that of `ALL` when only the default one matches."""
        is_default = self.specificity(self.default, code) > self.NOT_MATCHED
        return max(self.specificity(self.select, code), 0 if is_default else self.NOT_MATCHED)

    @classmethod
    def specificity(cls, selectors: list[str], code: str) -> int:
        """Return the length of the longest selector matching the code, 0 for `ALL`, or -1 when none matches."""
        matches = [
            0 if selector == cls.SELECTOR_ALL else len(selector)
            for selector in selectors
            if selector == cls.SELECTOR_ALL or code.startswith(selector)
        ]
        return max(matches, default=cls.NOT_MATCHED)


@dataclass(frozen=True)
class RuleOptions:
    """Raw rule selection options of a linter, each a list or a comma-separated string of codes, or None."""

    select: object
    extend_select: object
    ignore: object
    extend_ignore: object

    def to_selection(self, default_select: Iterable[str]) -> RuleSelection:
        """Resolve the options, using the linter's default selection when `select` is not set."""
        return RuleSelection(
            split_codes(self.select) + split_codes(self.extend_select),
            split_codes(self.ignore) + split_codes(self.extend_ignore),
            default_select if self.select is None else (),
        )
