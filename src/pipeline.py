"""
pipeline.py
Combines the rule-based lexicon matcher (extract.py) with the trained
ML classifiers (train.py output in models/) into one predict() function.

Strategy per attribute:
  1. Try rule-based matcher first (lexicon.py) - high accuracy, no training needed.
  2. If nothing found, fall back to the trained ML model (handles paraphrases).
  3. If neither finds anything, the value is null.
"""
import os
import pickle
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lexicon import ATTRIBUTES
from extract import extract_rule_based, normalize

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")

_MODEL_CACHE = {}


def _load_model(attr):
    if attr in _MODEL_CACHE:
        return _MODEL_CACHE[attr]
    path = os.path.join(MODEL_DIR, f"{attr}.pkl")
    if not os.path.exists(path):
        _MODEL_CACHE[attr] = None
        return None
    with open(path, "rb") as f:
        bundle = pickle.load(f)
    _MODEL_CACHE[attr] = bundle
    return bundle


def _ml_predict(attr, text):
    bundle = _load_model(attr)
    if bundle is None:
        return []
    X = bundle["vectorizer"].transform([normalize(text)])
    pred = bundle["classifier"].predict(X)
    labels = bundle["binarizer"].inverse_transform(pred)[0]
    return list(labels)


def predict(text: str, use_ml_fallback: bool = True) -> dict:
    rule_result = extract_rule_based(text)
    final = {}
    source = {}

    for attr in ATTRIBUTES:
        val = rule_result[attr]
        if val:
            final[attr] = val
            source[attr] = "rule"
            continue

        if use_ml_fallback:
            ml_hits = _ml_predict(attr, text)
            if ml_hits:
                final[attr] = ml_hits[0] if len(ml_hits) == 1 else ml_hits
                source[attr] = "ml"
                continue

        final[attr] = None
        source[attr] = "none"

    return {"attributes": final, "sources": source}