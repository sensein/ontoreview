"""Built-in rule codes: ``ORnnn`` (OntoReview), formerly ``OBnnn`` (DECISIONS.md D-055).

The old codes are still accepted wherever a user types or saved one (config, CLI, saved reviews).
"""

from __future__ import annotations

import re

_LEGACY = re.compile(r"^OB(\d{3})$")
_CURRENT = re.compile(r"^OR(\d{3})$")


def canonical(code: str) -> str:
    """``OB019`` → ``OR019``; any other code unchanged."""
    m = _LEGACY.match(code.strip()) if isinstance(code, str) else None
    return f"OR{m.group(1)}" if m else code


def legacy(code: str) -> str:
    """``OR019`` → ``OB019`` (the code saved review ids were computed from); any other code unchanged."""
    m = _CURRENT.match(code) if isinstance(code, str) else None
    return f"OB{m.group(1)}" if m else code


def is_legacy(code: str) -> bool:
    return isinstance(code, str) and bool(_LEGACY.match(code.strip()))


__all__ = ["canonical", "is_legacy", "legacy"]
