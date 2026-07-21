"""
test_pipeline.py
Lightweight smoke tests for the extraction pipeline (no server needed).
Run: python tests/test_pipeline.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from pipeline import predict


CASES = [
    ("Floor length chiffon bridesmaid dress with pleated bodice and V neckline "
     "available in sage and dusty blue",
     {"Fabric": "Chiffon", "Neckline": "V-Neck", "Length": "Floor Length",
      "Category": "Bridesmaid Dress"}),
    ("Lace mermaid wedding dress with long sleeves and scalloped hem",
     {"Silhouette": "Mermaid", "Fabric": "Lace", "Sleeve": "Long Sleeves",
      "Category": "Wedding Dress"}),
]


def run():
    passed = 0
    for text, expected in CASES:
        got = predict(text)["attributes"]
        ok = all(got.get(k) == v for k, v in expected.items())
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1
        print(f"[{status}] {text}")
        if not ok:
            print(f"   expected subset: {expected}")
            print(f"   got: {got}")
    print(f"\n{passed}/{len(CASES)} cases passed")


if __name__ == "__main__":
    run()