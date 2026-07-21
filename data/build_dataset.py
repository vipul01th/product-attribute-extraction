"""
build_dataset.py
Builds data/dataset.json: a labeled dataset of product descriptions.
Combines the 10 sample descriptions from the assignment brief (hand-labeled)
with 50 additional descriptions generated from templates using the same
controlled vocabulary, so text and labels always match correctly.
"""
import json
import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lexicon import LEXICON

random.seed(42)

SEED = [
    {
        "text": "Floor length chiffon bridesmaid dress with pleated bodice and V neckline available in sage and dusty blue",
        "labels": {
            "Silhouette": None, "Fabric": "Chiffon", "Neckline": "V-Neck",
            "Sleeve": None, "Length": "Floor Length", "Embellishment": "Pleated",
            "Color": ["Sage", "Dusty Blue"], "Category": "Bridesmaid Dress",
        },
    },
    {
        "text": "Sparkly sequin fitted prom gown featuring a deep illusion neckline and open back",
        "labels": {
            "Silhouette": "Sheath", "Fabric": "Sequin", "Neckline": "Illusion",
            "Sleeve": None, "Length": None, "Embellishment": "Sequined",
            "Color": None, "Category": "Prom Gown",
        },
    },
    {
        "text": "Off shoulder satin ball gown with corset bodice and sweep train in royal navy",
        "labels": {
            "Silhouette": "Ball Gown", "Fabric": "Satin", "Neckline": "Off-Shoulder",
            "Sleeve": None, "Length": "Sweep Train", "Embellishment": "Corset",
            "Color": "Royal Navy", "Category": None,
        },
    },
    {
        "text": "Lace mermaid wedding dress with long sleeves and scalloped hem",
        "labels": {
            "Silhouette": "Mermaid", "Fabric": "Lace", "Neckline": None,
            "Sleeve": "Long Sleeves", "Length": None, "Embellishment": "Scalloped",
            "Color": None, "Category": "Wedding Dress",
        },
    },
    {
        "text": "Short cocktail dress with feather trim and beaded waist detail",
        "labels": {
            "Silhouette": None, "Fabric": None, "Neckline": None,
            "Sleeve": None, "Length": "Mini", "Embellishment": ["Feather Trim", "Beaded"],
            "Color": None, "Category": "Cocktail Dress",
        },
    },
    {
        "text": "Tulle A line evening gown with floral embroidery and cap sleeves",
        "labels": {
            "Silhouette": "A-line", "Fabric": "Tulle", "Neckline": None,
            "Sleeve": "Cap Sleeves", "Length": None, "Embellishment": "Embroidered",
            "Color": None, "Category": "Evening Gown",
        },
    },
    {
        "text": "Stretch jersey sheath dress with ruched waist and side slit",
        "labels": {
            "Silhouette": "Sheath", "Fabric": "Jersey", "Neckline": None,
            "Sleeve": None, "Length": None, "Embellishment": "Ruched",
            "Color": None, "Category": None,
        },
    },
    {
        "text": "Strapless sweetheart neckline glitter gown with layered skirt",
        "labels": {
            "Silhouette": None, "Fabric": "Glitter", "Neckline": ["Sweetheart", "Strapless"],
            "Sleeve": "Strapless", "Length": None, "Embellishment": "Glitter",
            "Color": None, "Category": None,
        },
    },
    {
        "text": "One shoulder draped chiffon dress with high slit and empire waist",
        "labels": {
            "Silhouette": "Empire", "Fabric": "Chiffon", "Neckline": "One-Shoulder",
            "Sleeve": None, "Length": None, "Embellishment": "Draped",
            "Color": None, "Category": None,
        },
    },
    {
        "text": "Velvet winter formal dress with square neckline and puff sleeves",
        "labels": {
            "Silhouette": None, "Fabric": "Velvet", "Neckline": "Square",
            "Sleeve": "Puff Sleeves", "Length": None, "Embellishment": None,
            "Color": None, "Category": "Formal Dress",
        },
    },
]

SILHOUETTES = list(LEXICON["Silhouette"].keys())
FABRICS = list(LEXICON["Fabric"].keys())
NECKLINES = list(LEXICON["Neckline"].keys())
SLEEVES = list(LEXICON["Sleeve"].keys())
LENGTHS = list(LEXICON["Length"].keys())
EMBS = list(LEXICON["Embellishment"].keys())
COLORS = list(LEXICON["Color"].keys())
CATEGORIES = list(LEXICON["Category"].keys())

SURFACE = {attr: {canon: forms[0] for canon, forms in labels.items()}
           for attr, labels in LEXICON.items()}

TEMPLATES = [
    "{length} {fabric} {category} with {neckline} neckline and {sleeve} in {color}",
    "{silhouette} {fabric} {category} featuring a {neckline} neckline and {embellishment} detail",
    "{fabric} {silhouette} dress with {embellishment} and {sleeve} in {color}",
    "{length} {silhouette} {category} with {embellishment} bodice and {neckline} neckline",
    "{color} {fabric} {category} with {sleeve} and {embellishment} trim",
    "{silhouette} {category} in {fabric} with {neckline} neckline and {length}",
    "{fabric} {category} with {embellishment} and {neckline} neckline in {color}",
    "{length} {fabric} gown with {silhouette} silhouette and {sleeve}",
]


def fill(template):
    choices = {
        "silhouette": random.choice(SILHOUETTES),
        "fabric": random.choice(FABRICS),
        "neckline": random.choice(NECKLINES),
        "sleeve": random.choice(SLEEVES),
        "length": random.choice(LENGTHS),
        "embellishment": random.choice(EMBS),
        "color": random.choice(COLORS),
        "category": random.choice(CATEGORIES),
    }
    text = template.format(**{k: SURFACE[attr_name][v] for k, (attr_name, v) in {
        "silhouette": ("Silhouette", choices["silhouette"]),
        "fabric": ("Fabric", choices["fabric"]),
        "neckline": ("Neckline", choices["neckline"]),
        "sleeve": ("Sleeve", choices["sleeve"]),
        "length": ("Length", choices["length"]),
        "embellishment": ("Embellishment", choices["embellishment"]),
        "color": ("Color", choices["color"]),
        "category": ("Category", choices["category"]),
    }.items()})

    labels = {
        "Silhouette": choices["silhouette"] if "{silhouette}" in template else None,
        "Fabric": choices["fabric"] if "{fabric}" in template else None,
        "Neckline": choices["neckline"] if "{neckline}" in template else None,
        "Sleeve": choices["sleeve"] if "{sleeve}" in template else None,
        "Length": choices["length"] if "{length}" in template else None,
        "Embellishment": choices["embellishment"] if "{embellishment}" in template else None,
        "Color": choices["color"] if "{color}" in template else None,
        "Category": choices["category"] if "{category}" in template else None,
    }
    return text[0].upper() + text[1:], labels


generated = []
seen_texts = set(s["text"] for s in SEED)
while len(generated) < 50:
    t = random.choice(TEMPLATES)
    text, labels = fill(t)
    if text in seen_texts:
        continue
    seen_texts.add(text)
    generated.append({"text": text, "labels": labels})

dataset = []
for i, item in enumerate(SEED + generated, start=1):
    dataset.append({"id": i, "text": item["text"], "labels": item["labels"]})

out_path = os.path.join(os.path.dirname(__file__), "dataset.json")
with open(out_path, "w") as f:
    json.dump(dataset, f, indent=2)

print(f"Wrote {len(dataset)} labeled examples to {out_path}")