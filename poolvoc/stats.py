"""Shares, intervals, ranking stability and label-check scores."""
from __future__ import annotations

import math

import numpy as np


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """95% Wilson score interval for k out of n."""
    if n <= 0:
        raise ValueError("n must be positive")
    p, d = k / n, 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def shares(marks: np.ndarray, brands: np.ndarray, use: list[str] | None = None) -> np.ndarray:
    """Share of reviews with each issue. With `use`, the plain average of those brands' shares."""
    if use is None:
        return marks.mean(axis=0)
    return np.mean([marks[brands == b].mean(axis=0) for b in use], axis=0)


def first_place(marks: np.ndarray, brands: np.ndarray, use: list[str] | None = None,
                n_boot: int = 2000, seed: int = 0) -> np.ndarray:
    """How often each issue ranks first when reviews are redrawn within each brand. Ties are split."""
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(brands == b) for b in sorted(set(brands))]
    wins = np.zeros(marks.shape[1])
    for _ in range(n_boot):
        idx = np.concatenate([rng.choice(g, len(g)) for g in groups])
        s = shares(marks[idx], brands[idx], use)
        top = np.isclose(s, s.max())
        wins += top / top.sum()
    return wins / n_boot


def corrected(share: float, truth: np.ndarray, guess: np.ndarray) -> float:
    """A rule-based share, moved by the gap between checker and rules on the checked random sample."""
    return float(share + truth.mean() - guess.mean())


def stays_ahead(share: tuple[float, float], truth: np.ndarray, guess: np.ndarray, n_boot: int = 2000, seed: int = 0) -> float:
    """How often issue 0 stays ahead of issue 1 after that correction, when the checked reviews are redrawn."""
    rng, gap = np.random.default_rng(seed), truth.astype(float) - guess
    moves = np.array([gap[rng.integers(0, len(gap), len(gap))].mean(axis=0) for _ in range(n_boot)])
    return float(np.mean(share[0] + moves[:, 0] > share[1] + moves[:, 1]))


def score(truth: np.ndarray, guess: np.ndarray) -> dict:
    """Exact-set match and precision, recall, F1 over all issue marks."""
    tp, fp, fn = int((truth & guess).sum()), int((~truth & guess).sum()), int((truth & ~guess).sum())
    p, r = tp / (tp + fp) if tp + fp else 0.0, tp / (tp + fn) if tp + fn else 0.0
    exact = int((truth == guess).all(axis=1).sum())
    return {"n": len(truth), "exact": exact, "exact_ci": [round(100 * x, 1) for x in wilson(exact, len(truth))],
            "tp": tp, "fp": fp, "fn": fn, "precision": round(p, 3), "recall": round(r, 3),
            "f1": round(2 * p * r / (p + r) if p + r else 0.0, 3)}
