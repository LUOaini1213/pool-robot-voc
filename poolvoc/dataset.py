"""Clean the raw reviews: English check, repeats, and the random split fixed in docs/design.md."""
from __future__ import annotations

import random
import re
import unicodedata

SEED = 20261224
LOW = 2          # one- and two-star reviews are "low-star"
DEV_SHARE = 0.4  # share of low-star English reviews that may be read while writing the rules
FOREIGN = frozenset("""le la les des une est pas pour avec dans sur je mon nous vous que qui et ne se marche
der die das und ist nicht mit ein eine ich auf fur wird el los para con una por muy pero es no funciona
il per non con sono het een van niet""".split()) - {"die", "no", "se", "con", "van", "la", "per"}
ENGLISH = frozenset("""the a an and is it to not this app of for i my in on with but was have has you doesn't
can't won't great good bad work works working pool robot cleaner very easy love never useless terrible""".split())


def normalise(text: str) -> str:
    """Lower case, straight quotes, single spaces."""
    text = unicodedata.normalize("NFKC", text).replace("\u2019", "'").replace("\u2018", "'").replace("`", "'")
    return re.sub(r"\s+", " ", text).strip().lower()


def is_english(text: str) -> bool:
    """False when words of another language outnumber English ones, or most letters are not Latin."""
    text = normalise(text)
    letters = [c for c in text if c.isalpha()]
    if letters and sum(c < "\u0250" for c in letters) < 0.5 * len(letters):
        return False
    words = re.findall(r"[a-z\u00e0-\u00ff']+", text)
    foreign = sum(w in FOREIGN for w in words)
    return foreign < 2 or foreign <= sum(w in ENGLISH for w in words)


def valid_reviews(raw: list[dict]) -> tuple[list[dict], dict]:
    """Drop empty texts, repeated ids and repeated long texts per brand. Returns rows and drop counts."""
    out, ids, texts = [], set(), set()
    dropped = {"no_text": 0, "repeated_id": 0, "repeated_text": 0}
    for r in sorted(raw, key=lambda r: (r["brand"], r["country"], r["date"], r["key"])):
        body = normalise(f"{r['title']} {r['text']}")
        if not body:
            dropped["no_text"] += 1
        elif r["key"] in ids:
            dropped["repeated_id"] += 1
        elif len(body) > 20 and (r["brand"], body) in texts:
            dropped["repeated_text"] += 1
        else:
            ids.add(r["key"])
            texts.add((r["brand"], body))
            out.append({**r, "english": is_english(body)})
    return out, dropped


def split(rows: list[dict]) -> dict[str, str]:
    """key -> 'dev' or 'held' for low-star English reviews."""
    keys = sorted(r["key"] for r in rows if r["english"] and r["rating"] <= LOW)
    random.Random(SEED).shuffle(keys)
    cut = round(DEV_SHARE * len(keys))
    return {k: ("dev" if i < cut else "held") for i, k in enumerate(keys)}
