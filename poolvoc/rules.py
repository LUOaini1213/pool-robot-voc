"""Turn a review into a set of issues with the keyword rules in taxonomy.yaml."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from .dataset import normalise


@lru_cache(maxsize=None)
def taxonomy() -> dict:
    return yaml.safe_load((Path(__file__).with_name("taxonomy.yaml")).read_text(encoding="utf-8"))


ISSUES = tuple(taxonomy()["order"])


@lru_cache(maxsize=None)
def _compiled(kind: str) -> dict:
    return {i: re.compile(r"(?<![a-z0-9])(?:" + "|".join(taxonomy()["issues"][i][kind]) + ")") for i in ISSUES}


def mask(text: str, names: list[str]) -> str:
    """Swap product names for the word robot, so the rules need no brand words (names stay private)."""
    return re.sub(r"\b(?:" + "|".join(map(re.escape, names)) + r")\b", "robot", text, flags=re.I) if names else text


def label(title: str, text: str, kind: str = "patterns") -> list[str]:
    """Issues in taxonomy order. kind="simple" uses the plain one- or two-word list instead."""
    body = normalise(f"{title} . {text}")
    return [i for i, rx in _compiled(kind).items() if rx.search(body)]
