"""
train.py
Trains one multi-label text classifier per attribute (Silhouette, Fabric,
Neckline, Sleeve, Length, Embellishment, Color, Category) on the labeled
dataset, and saves them to models/.

Approach: TF-IDF (converts text to numbers) -> Logistic Regression
(learns which words point to which label). One small model per attribute,
because the dataset is small (60 rows) - a bigger/deeper model would just
memorize instead of learning patterns.
"""
import json
import os
import pickle
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer

sys.path.insert(0, os.path.dirname(__file__))
from lexicon import ATTRIBUTES
from extract import normalize

HERE = os.path.dirname(__file__)
DATA_PATH = os.path.join(HERE, "..", "data", "dataset.json")
MODEL_DIR = os.path.join(HERE, "..", "models")


def label_set(value):
    """Normalize a dataset label cell (None | str | list[str]) to a list."""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def train_and_save(dataset, attr, out_dir):
    texts = [normalize(row["text"]) for row in dataset]
    y_raw = [label_set(row["labels"].get(attr)) for row in dataset]

    mlb = MultiLabelBinarizer()
    Y = mlb.fit_transform(y_raw)

    if Y.shape[1] == 0:
        return None

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    X = vectorizer.fit_transform(texts)

    clf = OneVsRestClassifier(LogisticRegression(max_iter=1000, class_weight="balanced"))
    clf.fit(X, Y)

    bundle = {"vectorizer": vectorizer, "classifier": clf, "binarizer": mlb}
    path = os.path.join(out_dir, f"{attr}.pkl")
    with open(path, "wb") as f:
        pickle.dump(bundle, f)
    return path


def main():
    with open(DATA_PATH) as f:
        dataset = json.load(f)

    os.makedirs(MODEL_DIR, exist_ok=True)
    for attr in ATTRIBUTES:
        path = train_and_save(dataset, attr, MODEL_DIR)
        status = f"saved -> {path}" if path else "skipped (no labels)"
        print(f"[{attr}] {status}")


if __name__ == "__main__":
    main()