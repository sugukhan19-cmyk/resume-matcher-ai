"""Find skills in free text and map every spelling to one canonical name."""
import json
import re
from functools import lru_cache
from pathlib import Path

TAXONOMY_PATH = Path(__file__).resolve().parents[3] / "data" / "taxonomy.json"


@lru_cache(maxsize=1)
def _load():
    taxonomy = json.loads(TAXONOMY_PATH.read_text(encoding="utf-8"))
    lookup = {alias: name for name, aliases in taxonomy.items() for alias in aliases}
    # longest first, so "react native" wins over "react"
    parts = [
        r"\s+".join(re.escape(word) for word in alias.split())
        for alias in sorted(lookup, key=len, reverse=True)
    ]
    # no letter, digit or symbol may touch a match; a sentence-ending dot is fine
    pattern = re.compile(
        r"(?<![A-Za-z0-9_+#.&])(?:" + "|".join(parts) + r")(?![A-Za-z0-9_+#&])(?!\.[A-Za-z0-9])",
        re.IGNORECASE,
    )
    return lookup, pattern


def extract_skills(text: str) -> dict:
    """Return sorted unique canonical skills and the raw aliases that matched."""
    lookup, pattern = _load()
    raw = [match.group(0) for match in pattern.finditer(text or "")]
    canonical = {lookup[" ".join(item.lower().split())] for item in raw}
    return {"canonical_skills": sorted(canonical), "matched_aliases": sorted(set(raw))}
