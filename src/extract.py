"""
extract.py
Rule-based extraction engine. Normalizes the input text and matches it
against the controlled vocabulary in lexicon.py, using longest-phrase-first
matching so "off shoulder" wins over a bare "shoulder".
"""
import re
from lexicon import LEXICON, ATTRIBUTES


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s\-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _all_matches_for_attribute(norm_text: str, attr: str):
    """Return every canonical label for `attr` whose surface form appears
    in norm_text, longest-phrase-first."""
    hits = []
    labels = LEXICON[attr]
    surface_pairs = [(canon, form) for canon, forms in labels.items() for form in forms]
    surface_pairs.sort(key=lambda p: len(p[1]), reverse=True)
    covered = [False] * len(norm_text)

    for canon, form in surface_pairs:
        for m in re.finditer(re.escape(form), norm_text):
            start, end = m.start(), m.end()
            if any(covered[start:end]):
                continue
            hits.append(canon)
            for i in range(start, end):
                covered[i] = True
            break

    seen = []
    for h in hits:
        if h not in seen:
            seen.append(h)
    return seen


def extract_rule_based(text: str) -> dict:
    """Extract all attributes from a single description using the lexicon."""
    norm = normalize(text)
    result = {}
    for attr in ATTRIBUTES:
        hits = _all_matches_for_attribute(norm, attr)
        if not hits:
            result[attr] = None
        elif len(hits) == 1:
            result[attr] = hits[0]
        else:
            result[attr] = hits
    return result