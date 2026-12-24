"""The committed files agree with each other and give nothing away."""
import csv
import json
import re
import subprocess
from pathlib import Path

import run

ROOT = Path(__file__).resolve().parents[1]


def labels():
    with open(ROOT / "data" / "labels.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_results_and_readme_are_current():
    for name, text in {**run.build()}.items():
        assert (ROOT / name).read_text(encoding="utf-8") == text, name
    res = {k: json.loads((ROOT / "results" / f"{k}.json").read_text(encoding="utf-8")) for k in ("coverage", "ranking", "label_check", "evidence")}
    assert (ROOT / "README.md").read_text(encoding="utf-8") == run.render(ROOT, res)


def test_labels_hold_no_text():
    rows = labels()
    allowed = {"id": r"r\d{4}", "brand": "[A-F]", "country": "us|ca|gb|au", "rating": "[1-5]", "year": r"20\d\d", "part": "|dev|held"}
    for r in rows:
        for k, v in r.items():
            assert re.fullmatch(allowed.get(k, "[01]"), v), (k, v)
    assert len({r["id"] for r in rows}) == len(rows) >= 600


def test_check_sample_is_100_untouched_reviews():
    part = {r["id"]: r["part"] for r in labels()}
    for name in ("check_ai.csv", "check_simple.csv"):
        with open(ROOT / "data" / name, encoding="utf-8") as f:
            ids = [r["id"] for r in csv.DictReader(f)]
        assert len(set(ids)) == 100 and {part[i] for i in ids} == {"held"}


def test_ranking_numbers_by_hand_count():
    low = [r for r in labels() if int(r["rating"]) <= 2 and r["english"] == "1"]
    rank = json.loads((ROOT / "results" / "ranking.json").read_text(encoding="utf-8"))
    assert rank["n"] == len(low)
    for t in rank["table"]:
        k = sum(r[t["issue"]] == "1" for r in low)
        assert t["reviews"] == k and t["share"] == round(100 * k / len(low), 1) and t["low"] < t["share"] < t["high"]
    small = {b for b in "ABCDEF" if sum(r["brand"] == b for r in low) < 30}
    assert small and not small & set(rank["ranked_brands"]) and not small & set(rank["per_brand"])


def test_evidence_counts_each_review_once():
    low = [r for r in labels() if int(r["rating"]) <= 2 and r["english"] == "1"]
    ev = json.loads((ROOT / "results" / "evidence.json").read_text(encoding="utf-8"))
    for e in ev.values():
        assert e["reviews"] == sum(any(r[i] == "1" for i in e["issues"]) for r in low)


def test_private_folder_is_never_tracked():
    out = subprocess.run(["git", "ls-files", "private"], cwd=ROOT, capture_output=True, text=True)
    assert out.stdout == ""
    assert "private/" in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_leak_finder_sees_names_and_quotes():
    from tools.leak_check import find, grams
    quotes = grams("the green heron ate seven of my socks today")
    assert find({"a.md": "Made by ACME.", "b.md": "A green heron ate seven of my socks."}, ["acme"], quotes)[0] == "a.md: acme"
    assert any("quotes" in h for h in find({"b.md": "green heron ate seven of my socks"}, [], quotes))
    assert find({"c.md": "Nothing here at all, really nothing here"}, ["acme"], quotes) == []
