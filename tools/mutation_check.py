"""Break the code on purpose, one place at a time, and confirm that a test fails each time.

Runs in a temporary copy. A change that only stops the tests from starting does not count as caught.
Result: results/mutation.json
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MUTATIONS = [  # file, original, broken, what it means
    ("poolvoc/dataset.py", "len(body) > 20 and", "len(body) > 2000 and", "repeated texts are kept"),
    ("poolvoc/dataset.py", 'r["english"] and r["rating"] <= LOW', 'r["rating"] <= LOW', "other languages enter the split"),
    ("poolvoc/dataset.py", ".replace(\"\\u2019\", \"'\")", "", "curly apostrophes break the rules"),
    ("poolvoc/dataset.py", "DEV_SHARE = 0.4", "DEV_SHARE = 0.6", "wrong split between tuning and checking"),
    ("poolvoc/dataset.py", "foreign < 2 or", "foreign < 1 or", "one foreign word drops an English review"),
    ("poolvoc/rules.py", 'r"(?<![a-z0-9])(?:"', 'r"(?:"', "keywords match inside other words"),
    ("poolvoc/rules.py", 'f"{title} . {text}"', 'f"{text}"', "titles are ignored"),
    ("poolvoc/fetch.py", 'if rating is None:', 'if rating is ET:', "the app's own entry is read as a review"),
    ("poolvoc/fetch.py", "SORTS[attempt % len(SORTS)]", "SORTS[0]", "retries ask the same empty address"),
    ("poolvoc/fetch.py", "seen.setdefault(r[\"key\"], r)", "seen[r[\"key\"]] = r", "a later pull overwrites the first copy"),
    ("poolvoc/stats.py", "p + z * z / (2 * n)", "p", "the interval is not a Wilson interval"),
    ("poolvoc/stats.py", "if use is None:", "if True:", "equal-brand shares follow brand size"),
    ("poolvoc/stats.py", "top / top.sum()", "top", "ties are counted twice"),
    ("poolvoc/stats.py", "for b in sorted(set(brands))", "for b in [slice(None)]", "redraws ignore brands"),
    ("poolvoc/stats.py", "(truth == guess).all(axis=1)", "(truth == guess).any(axis=1)", "a partly right review counts as fully right"),
    ("poolvoc/stats.py", "share + truth.mean() - guess.mean()", "share - truth.mean() + guess.mean()", "labelling errors are corrected the wrong way"),
    ("poolvoc/stats.py", "truth.astype(float) - guess", "0 * truth.astype(float)", "the order ignores labelling errors"),
    ("run.py", "MIN_LOW = 30", "MIN_LOW = 20", "a brand with too few reviews is ranked"),
    ("run.py", "marks[:, cols].any(axis=1), truth", "marks[:, cols].sum(axis=1), truth", "a review with two problems counts twice"),
    ("tools/summarise_compare.py", 'if not c["source_url"].startswith("https://")', 'if False', "table cells without a source pass"),
    ("tools/fetch_recalls.py", '{r["RecallNumber"]: r for r in recalls', '{id(r): r for r in recalls', "the same recall is counted twice"),
]


def run_tests(where: Path) -> tuple[str, str]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "2"}
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"], cwd=where, env=env,
                       capture_output=True, text=True, timeout=120)
    failed = next((x.split(" ")[1].split("::")[-1].split("[")[0] for x in r.stdout.splitlines() if x.startswith("FAILED ")), "")
    return {0: "passed", 1: "failed"}.get(r.returncode, "error"), failed


def main() -> int:
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "copy"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "private", "__pycache__"))
        if run_tests(copy)[0] != "passed":
            print("the unbroken copy does not pass")
            return 1
        for file, old, new, meaning in MUTATIONS:
            path = copy / file
            good = path.read_text(encoding="utf-8")
            if good.count(old) != 1:
                print(f"{file}: {old!r} found {good.count(old)} times")
                return 1
            path.write_text(good.replace(old, new), encoding="utf-8", newline="\n")
            outcome, test = run_tests(copy)
            path.write_text(good, encoding="utf-8", newline="\n")
            results.append({"file": file, "broken": meaning, "caught": outcome == "failed", "by": test})
            print(results[-1], flush=True)
    out = {"mutations": len(results), "caught": sum(r["caught"] for r in results), "results": results}
    if "--no-write" not in sys.argv:
        (ROOT / "results" / "mutation.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{out['caught']} of {out['mutations']} caught")
    return 0 if out["caught"] == out["mutations"] else 1


if __name__ == "__main__":
    sys.exit(main())
