"""Recompute every result and the README from the committed labels: python run.py (--check only compares)."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

from poolvoc.dataset import LOW
from poolvoc.readme import render
from poolvoc.rules import ISSUES, taxonomy
from poolvoc.stats import corrected, first_place, score, shares, stays_ahead, wilson

ROOT = Path(__file__).resolve().parent
MIN_LOW = 30  # brands with fewer low-star reviews are not ranked
OPPORTUNITIES = {"controls_without_app": ("app_fault", "account_login"), "setup_that_explains": ("connection", "pairing"),
                 "status_you_can_trust": ("control_schedule",)}


def read(name: str) -> list[dict]:
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def matrix(rows: list[dict]) -> np.ndarray:
    return np.array([[r[i] == "1" for i in ISSUES] for r in rows], dtype=bool)


def pct(x: float) -> float:
    return round(100 * float(x), 1)


def coverage(rows: list[dict]) -> dict:
    out = {"valid_reviews": len(rows), "english": sum(r["english"] == "1" for r in rows),
           "low_star": sum(int(r["rating"]) <= LOW for r in rows)}
    low = [r for r in rows if int(r["rating"]) <= LOW and r["english"] == "1"]
    out["low_star_english"] = len(low)
    out["years"] = [min(r["year"] for r in rows), max(r["year"] for r in rows)]
    out["by_brand_country"] = {b: {c: sum(r["brand"] == b and r["country"] == c for r in rows)
                                   for c in ("us", "ca", "gb", "au")} for b in "ABCDEF"}
    out["low_star_english_by_brand"] = {b: sum(r["brand"] == b for r in low) for b in "ABCDEF"}
    return out


def ranking(low: list[dict]) -> dict:
    marks, brands = matrix(low), np.array([r["brand"] for r in low])
    ranked = [b for b in "ABCDEF" if (brands == b).sum() >= MIN_LOW]
    recent = np.array([r["recent"] == "1" for r in low])
    equal, p_pool, p_equal = shares(marks, brands, ranked), first_place(marks, brands), first_place(marks, brands, ranked)
    table = []
    for j, i in enumerate(ISSUES):
        k = int(marks[:, j].sum())
        lo, hi = wilson(k, len(low))
        table.append({"issue": i, "title": taxonomy()["issues"][i]["title"], "reviews": k, "share": pct(k / len(low)),
                      "low": pct(lo), "high": pct(hi), "equal_brand_share": pct(equal[j]),
                      "recent_share": pct(marks[recent, j].mean()),
                      "first_pooled": pct(p_pool[j]), "first_equal_brand": pct(p_equal[j])})
    table.sort(key=lambda t: -t["reviews"])
    per_brand = {}
    for b in ranked:
        m = marks[brands == b]
        order = np.argsort(-m.sum(axis=0), kind="stable")
        per_brand[b] = {"n": len(m), "issues": [
            {"issue": ISSUES[j], "reviews": int(m[:, j].sum()), "share": pct(m[:, j].mean()),
             "low": pct(wilson(int(m[:, j].sum()), len(m))[0]), "high": pct(wilson(int(m[:, j].sum()), len(m))[1])}
            for j in order]}
    none = int((~marks.any(axis=1)).sum())
    return {"n": len(low), "n_recent": int(recent.sum()), "ranked_brands": ranked, "table": table,
            "no_issue": none, "no_issue_share": pct(none / len(low)),
            "per_brand": per_brand}


def check(rows: list[dict]) -> dict:
    ai = read("check_ai.csv")
    by_id = {r["id"]: r for r in rows}
    ids = [r["id"] for r in ai]
    truth, rules = matrix(ai), matrix([by_id[i] for i in ids])
    simple = matrix(read("check_simple.csv"))
    per = {}
    for j, i in enumerate(ISSUES):
        tp, marked, real = int((truth[:, j] & rules[:, j]).sum()), int(rules[:, j].sum()), int(truth[:, j].sum())
        per[i] = {"reader": real, "rules": marked, "both": tp,
                  "precision": round(tp / marked, 2) if marked else None, "recall": round(tp / real, 2) if real else None,
                  "usable": bool(marked and tp / marked >= 0.6)}
    low = matrix([r for r in rows if int(r["rating"]) <= LOW and r["english"] == "1"]).mean(axis=0)
    top = np.argsort(-low, kind="stable")[:4]
    fixed = {ISSUES[j]: pct(corrected(low[j], truth[:, j], rules[:, j])) for j in top}
    brands = [by_id[i]["brand"] for i in ids]
    return {"checked_by": "an AI assistant, which also wrote the rules", "rules": score(truth, rules),
            "simple": score(truth, simple), "per_issue": per, "corrected_share": fixed,
            "first_stays_ahead_of_second": pct(stays_ahead(low[top[:2]], truth[:, top[:2]], rules[:, top[:2]])),
            "checked_by_brand": {b: brands.count(b) for b in "ABCDEF"}}


def evidence(low: list[dict], rows: list[dict]) -> dict:
    """For each opportunity: low-star reviews with any of its issues, and how the reader's 100 compare."""
    marks, brands = matrix(low), np.array([r["brand"] for r in low])
    ranked = [b for b in "ABCDEF" if (brands == b).sum() >= MIN_LOW]
    ai, by_id = read("check_ai.csv"), {r["id"]: r for r in rows}
    truth, rules = matrix(ai), matrix([by_id[r["id"]] for r in ai])
    out = {}
    for name, issues in OPPORTUNITIES.items():
        cols = [ISSUES.index(i) for i in issues]
        hit, t, g = marks[:, cols].any(axis=1), truth[:, cols].any(axis=1), rules[:, cols].any(axis=1)
        lo, hi = wilson(int(hit.sum()), len(low))
        out[name] = {"issues": list(issues), "reviews": int(hit.sum()), "of": len(low), "share": pct(hit.mean()),
                     "low": pct(lo), "high": pct(hi), "equal_brand_share": pct(shares(hit[:, None], brands, ranked)[0]),
                     "check_reader": int(t.sum()), "check_rules": int(g.sum()), "check_both": int((t & g).sum())}
    return out


def build() -> dict[str, str]:
    rows = read("labels.csv")
    low = [r for r in rows if int(r["rating"]) <= LOW and r["english"] == "1"]
    res = {"coverage": coverage(rows), "ranking": ranking(low), "label_check": check(rows),
           "evidence": evidence(low, rows)}
    return {f"results/{k}.json": json.dumps(v, indent=1) + "\n" for k, v in res.items()}


def main() -> int:
    files = build()
    files["README.md"] = render(ROOT, {k[8:-5]: json.loads(v) for k, v in files.items()})
    stale = [n for n, t in files.items() if not (ROOT / n).exists() or (ROOT / n).read_text(encoding="utf-8") != t]
    if "--check" in sys.argv:
        print("out of date: " + ", ".join(stale) if stale else "all results match the committed labels")
        return bool(stale)
    for n, t in files.items():
        (ROOT / n).write_text(t, encoding="utf-8", newline="\n")
    print("wrote " + ", ".join(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
