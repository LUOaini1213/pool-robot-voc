"""Search every tracked file and commit message for brand names, app ids and review text. Needs private/."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from poolvoc.dataset import normalise  # noqa: E402

RUN = 6  # words in a row that count as quoted review text


def grams(text: str) -> set:
    w = re.findall(r"[a-z0-9']+", normalise(text))
    return {" ".join(w[i:i + RUN]) for i in range(len(w) - RUN + 1)}


def find(files: dict[str, str], secrets: list[str], quotes: set) -> list[str]:
    out = [f"{n}: {s}" for n, t in files.items() for s in secrets if s.lower() in t.lower()]
    return out + [f"{n}: quotes a review: {g}" for n, t in files.items() for g in sorted(grams(t) & quotes)]


def main() -> int:
    priv = ROOT / "private"
    apps = json.loads((priv / "apps.json").read_text(encoding="utf-8"))
    secrets = json.loads((priv / "names.json").read_text(encoding="utf-8")) + json.loads((priv / "extra_words.json").read_text(encoding="utf-8"))
    secrets += [v for a in apps.values() for v in a.values()]
    quotes = set().union(*(grams(r["title"] + " . " + r["text"]) for r in json.loads((priv / "reviews.json").read_text(encoding="utf-8"))))

    def git(*a):
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    files = {n: (ROOT / n).read_text(encoding="utf-8") for n in git("ls-files").splitlines()}
    files["all commits"] = git("log", "-p", "--all")
    hits = find(files, secrets, quotes)
    print("\n".join(hits) or f"clean: {len(files) - 1} files and all commits, {len(secrets)} names and ids, {len(quotes)} word runs")
    return bool(hits)


if __name__ == "__main__":
    sys.exit(main())
