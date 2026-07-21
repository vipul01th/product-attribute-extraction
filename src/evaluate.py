"""
evaluate.py
Evaluates the pipeline against a held-out test split of data/dataset.json.
Reports per-attribute accuracy, precision, recall, F1, and overall macro F1,
plus shows concrete failure cases.

Run: python src/evaluate.py
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from lexicon import ATTRIBUTES
from pipeline import predict

HERE = os.path.dirname(__file__)
DATA_PATH = os.path.join(HERE, "..", "data", "dataset.json")

random.seed(7)

PARAPHRASE_SET = [
    {
        "text": "A gorgeous floor-sweeping gown made of soft chiffon, with beading scattered across the bodice, ideal for a bridesmaid",
        "labels": {"Length": "Floor Length", "Fabric": "Chiffon",
                    "Embellishment": "Beaded", "Category": "Bridesmaid Dress"},
    },
    {
        "text": "This wedding gown skims the floor in richly beaded lace, with sleeves running the full length of the arm",
        "labels": {"Category": "Wedding Dress", "Fabric": "Lace",
                    "Embellishment": "Beaded", "Sleeve": "Long Sleeves"},
    },
    {
        "text": "A glittering, fitted evening piece with no straps at all and a plunging illusion cut at the chest",
        "labels": {"Fabric": "Glitter", "Neckline": "Illusion", "Sleeve": "Strapless"},
    },
    {
        "text": "Knee-skimming party dress in emerald with a ruffled, feathery hem",
        "labels": {"Length": "Knee Length", "Color": "Emerald", "Embellishment": "Feather Trim"},
    },
    {
        "text": "Soft tulle prom dress, A-shaped skirt, short capped sleeves and hand-embroidered flowers",
        "labels": {"Fabric": "Tulle", "Silhouette": "A-line", "Category": "Prom Gown",
                    "Sleeve": "Cap Sleeves", "Embellishment": "Embroidered"},
    },
]


def as_set(v):
    if v is None:
        return set()
    if isinstance(v, list):
        return set(v)
    return {v}


def score(gold_rows):
    per_attr = {a: {"tp": 0, "fp": 0, "fn": 0, "exact": 0, "n": 0} for a in ATTRIBUTES}
    failures = []

    for row in gold_rows:
        pred = predict(row["text"])["attributes"]
        for attr in ATTRIBUTES:
            gold = as_set(row["labels"].get(attr))
            got = as_set(pred.get(attr))
            per_attr[attr]["n"] += 1
            if gold == got:
                per_attr[attr]["exact"] += 1
            per_attr[attr]["tp"] += len(gold & got)
            per_attr[attr]["fp"] += len(got - gold)
            per_attr[attr]["fn"] += len(gold - got)
            if gold != got:
                failures.append({
                    "text": row["text"], "attribute": attr,
                    "gold": sorted(gold), "predicted": sorted(got),
                })

    report = {}
    macro_f1s = []
    for attr, c in per_attr.items():
        precision = c["tp"] / (c["tp"] + c["fp"]) if (c["tp"] + c["fp"]) else (1.0 if c["fn"] == 0 else 0.0)
        recall = c["tp"] / (c["tp"] + c["fn"]) if (c["tp"] + c["fn"]) else 1.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        accuracy = c["exact"] / c["n"] if c["n"] else 0.0
        report[attr] = {
            "accuracy_exact_match": round(accuracy, 3),
            "precision": round(precision, 3),
            "recall": round(recall, 3),
            "f1": round(f1, 3),
            "n": c["n"],
        }
        macro_f1s.append(f1)

    overall_f1 = sum(macro_f1s) / len(macro_f1s)
    return report, round(overall_f1, 3), failures


def main():
    with open(DATA_PATH) as f:
        dataset = json.load(f)

    idx = list(range(len(dataset)))
    random.shuffle(idx)
    split = int(0.8 * len(idx))
    test_rows = [dataset[i] for i in idx[split:]]

    print("=" * 70)
    print(f"HELD-OUT SPLIT of labeled dataset  (n={len(test_rows)})")
    print("=" * 70)
    report, overall_f1, failures = score(test_rows)
    print(json.dumps(report, indent=2))
    print(f"\nOverall macro F1: {overall_f1}")

    print("\n" + "=" * 70)
    print(f"UNSEEN PARAPHRASE SET (n={len(PARAPHRASE_SET)})")
    print("=" * 70)
    report2, overall_f1_2, failures2 = score(PARAPHRASE_SET)
    print(json.dumps(report2, indent=2))
    print(f"\nOverall macro F1: {overall_f1_2}")

    all_failures = failures + failures2
    print("\n" + "=" * 70)
    print(f"SAMPLE FAILURE CASES ({min(8, len(all_failures))} of {len(all_failures)})")
    print("=" * 70)
    for f in all_failures[:8]:
        print(f"- text: {f['text']}")
        print(f"  attribute: {f['attribute']}  gold={f['gold']}  predicted={f['predicted']}")

    out = {
        "held_out_split": {"report": report, "overall_macro_f1": overall_f1, "n": len(test_rows)},
        "paraphrase_set": {"report": report2, "overall_macro_f1": overall_f1_2, "n": len(PARAPHRASE_SET)},
        "failure_examples": all_failures[:20],
    }
    out_path = os.path.join(HERE, "..", "data", "metrics.json")
    with open(out_path, "w") as fh:
        json.dump(out, fh, indent=2)
    print(f"\nSaved full metrics to {out_path}")


if __name__ == "__main__":
    main()