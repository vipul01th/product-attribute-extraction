# Product Attribute Extraction

Converts unstructured fashion product descriptions into structured
attributes: **Silhouette, Fabric, Neckline, Sleeve, Length, Embellishment,
Color, Category**.

Example:

'''Input: "Floor length chiffon bridesmaid dress with pleated bodice and
V neckline available in sage and dusty blue"

Output:
{
"Silhouette": null,
"Fabric": "Chiffon",
"Neckline": "V-Neck",
"Sleeve": null,
"Length": "Floor Length",
"Embellishment": "Pleated",
"Color": ["Sage", "Dusty Blue"],
"Category": "Bridesmaid Dress"
}'''


## Project layout
'''data/
build_dataset.py generates the labeled dataset
dataset.json 60 labeled product descriptions
metrics.json evaluation results
models/ trained per-attribute classifiers (.pkl)
src/
lexicon.py controlled vocabulary for every attribute
extract.py rule-based matching engine
train.py trains the ML classifiers
pipeline.py combines rules + ML into predict()
evaluate.py computes accuracy / F1 / failure cases
api.py FastAPI app, POST /extract
tests/
test_pipeline.py smoke tests
requirements.txt'''


## Approach

### Why hybrid (rules + ML), not pure deep learning

Fashion attribute vocabulary is small and highly regular — "V neckline",
"cap sleeves", "floor length" appear in near-fixed phrasing. So:

1. **Rule/lexicon engine** (`src/extract.py`) matches known phrases
   directly against a controlled vocabulary (`src/lexicon.py`). This
   needs zero training data and gets very high precision, because
   merchandising copy is usually written from a style guide anyway.

2. **Trained ML fallback** (`src/train.py`) — TF-IDF (1-2 grams) +
   one-vs-rest Logistic Regression, one classifier per attribute — is
   used only when the rule engine finds no match, to catch paraphrased
   descriptions. With only 60 labeled rows, a small linear model is the
   right size; a deep model would overfit.

`src/pipeline.py::predict()` runs the rule engine first, falls back to
ML per attribute, and is the single function used by both the API and
the evaluator.

Every attribute is **multi-label** (a description can name two colors,
e.g. "sage and dusty blue"), so each attribute predicts a set of zero or
more values rather than a single class.

### Dataset (60 rows)

10 hand-labeled descriptions from the assignment brief + 50 generated
from templates that recombine the same controlled vocabulary
(`data/build_dataset.py`), so every generated example's labels are
guaranteed consistent with its text.

## Running it

'''pip install -r requirements.txt
python data/build_dataset.py # builds data/dataset.json
python src/train.py # trains models/*.pkl
python tests/test_pipeline.py # quick smoke test
uvicorn src.api:app --reload --port 8000'''

Then open `http://127.0.0.1:8000/docs` and try `POST /extract`.

## Evaluation

'''python src/evaluate.py'''

Reports per-attribute accuracy/precision/recall/F1 and overall macro-F1
on two slices:

- **Held-out split of the labeled dataset** (12 rows): macro F1 ≈ 0.97 —
  close to the lexicon's own phrasing, so mostly measures the rule engine.
- **Unseen paraphrase set** (5 hand-written sentences with different
  wording): macro F1 ≈ 0.59 — a fairer read on how well the ML fallback
  generalizes to phrasing it hasn't seen.

### Common failure cases

- **Words shared across attributes.** "sequin trim" can make `Fabric`
  fire as `Sequin` even when the base fabric is something else — the
  lexicon has no sense that a word is "already claimed" by another
  attribute.
- **`Strapless` is ambiguous** between Neckline and Sleeve by
  construction (a strapless dress has neither a neckline seam nor
  sleeves), so it can produce an extra hit a stricter schema wouldn't
  count.
- **Paraphrased sleeve/length descriptions** ("sleeves running the full
  length of the arm") are the weakest spot for the ML fallback — with
  only 60 training rows it hasn't seen enough phrasing variety to
  generalize past the literal lexicon strings.

## Limitations & what a production version would add

- Real catalog descriptions (thousands, human-labeled) instead of a
  60-row demo set.
- A learned entity-boundary step (e.g. spaCy NER) to resolve which
  attribute a word belongs to in a sentence, instead of string matching.
- Category-specific lexicons (activewear, menswear, footwear each need
  different vocabularies).