"""Frozen Sinhala review policy: the term rules plus a calibrated TF-IDF second look.

The English brief sends FinBERT exclusions to a TF-IDF second look with a reading budget
(src/bank_intel/publication/second_look.py). Here the term rules are the first pass and the
character TF-IDF model recovers rule misses. The cutoff is chosen on the calibration days,
never on the test days, and the policy is stored as plain JSON with its own hash.
"""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from .relevance import matched_terms, normalize


POLICY_FILE = "policy.json"
READING_BUDGET_PER_DAY = 8
NGRAMS = (2, 5)
MAX_FEATURES = 50_000


def text(row):
    return f"{row['title']}\n{row['body']}"


def fit_char_model(train):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from threadpoolctl import threadpool_limits

    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=NGRAMS, max_features=MAX_FEATURES, preprocessor=normalize)
    classifier = LogisticRegression(class_weight="balanced", max_iter=500, random_state=0)
    with threadpool_limits(limits=1):
        classifier.fit(vectorizer.fit_transform([text(row) for row in train]), [row["label"] == "KEEP" for row in train])
    return vectorizer, classifier


def choose_cutoff(calibration, rule_flags, probabilities, budget_per_day=READING_BUDGET_PER_DAY):
    """Most recovered calibration KEEP stories within the reading budget, then fewest extra reads.

    Calibration days must include stories the rules miss. Without them the cutoff has nothing to
    recover and would silently switch the second look off, so fitting stops instead.
    """
    days = len({row["published_at"][:10] for row in calibration})
    capacity = budget_per_day * days
    options = []
    for cutoff in (i / 40 for i in range(1, 40)):
        extra = [row for row, flagged, p in zip(calibration, rule_flags, probabilities, strict=True) if not flagged and p >= cutoff]
        if len(extra) <= capacity:
            options.append(((sum(row["label"] == "KEEP" for row in extra), -len(extra)), cutoff))
    best = None
    if options:
        top = max(key for key, _ in options)
        # Equal outcomes span a range of cutoffs; its middle keeps a margin from the scores on both sides.
        tied = [cutoff for key, cutoff in options if key == top]
        cutoff = tied[len(tied) // 2]
        best = (top, {"cutoff": cutoff, "recovered_keep": top[0], "extra_reads": -top[1], "capacity": capacity,
                      "equivalent_cutoffs": [tied[0], tied[-1]]})
    if best is None:
        raise ValueError("no TF-IDF cutoff fits the calibration reading budget")
    if not best[1]["recovered_keep"]:
        raise ValueError("the rules miss no calibration KEEP story, so the second-look cutoff cannot be chosen; "
                         "add calibration days that were not used to write the term list")
    return best[1]


def review_score(rows, flags):
    tp = sum(f and r["label"] == "KEEP" for r, f in zip(rows, flags, strict=True))
    fp = sum(f and r["label"] == "NOISE" for r, f in zip(rows, flags, strict=True))
    keep = sum(r["label"] == "KEEP" for r in rows)
    groups = {r["event_group"] for r in rows if r["label"] == "KEEP"}
    found = {r["event_group"] for r, f in zip(rows, flags, strict=True) if f and r["label"] == "KEEP"}
    return {
        "articles": len(rows), "keep": keep, "found_keep": tp, "missed_keep": keep - tp, "flagged_noise": fp,
        "review_queue": tp + fp, "recall": tp / keep if keep else None, "precision": tp / (tp + fp) if tp + fp else None,
        "keep_events": len(groups), "keep_events_found": len(found),
        "critical": sum(r["critical"] for r in rows),
        "critical_misses": sum(r["critical"] and not f for r, f in zip(rows, flags, strict=True)),
        "missed_ids": [r["id"] for r, f in zip(rows, flags, strict=True) if r["label"] == "KEEP" and not f],
    }


class ReviewPolicy:
    def __init__(self, vectorizer, classifier, cutoff, manifest):
        self.vectorizer, self.classifier, self.cutoff, self.manifest = vectorizer, classifier, cutoff, manifest

    def probabilities(self, rows):
        from threadpoolctl import threadpool_limits

        if not rows:
            return []
        with threadpool_limits(limits=1):
            return self.classifier.predict_proba(self.vectorizer.transform([text(row) for row in rows]))[:, 1].tolist()

    def assess(self, rows):
        """Return one review decision per row, with the evidence that produced it."""
        output = []
        for row, probability in zip(rows, self.probabilities(rows), strict=True):
            terms = matched_terms(row["title"], row["body"])
            reasons = (["sinhala_terms"] if terms else []) + (["tfidf_second_look"] if probability >= self.cutoff else [])
            output.append({"review": bool(reasons), "reasons": reasons, "terms": terms, "tfidf_keep_score": round(probability, 6)})
        return output

    def save(self, directory):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=False)
        model = {
            "vocabulary": {term: int(index) for term, index in self.vectorizer.vocabulary_.items()},
            "idf": self.vectorizer.idf_.tolist(),
            "coef": self.classifier.coef_[0].tolist(), "intercept": float(self.classifier.intercept_[0]),
        }
        raw = json.dumps(model, ensure_ascii=False, sort_keys=True).encode("utf-8")
        (directory / "tfidf_model.json").write_bytes(raw)
        manifest = {**self.manifest, "cutoff": self.cutoff, "tfidf_model_sha256": sha256(raw).hexdigest(),
                    "tfidf": {"analyzer": "char", "ngram_range": list(NGRAMS), "max_features": MAX_FEATURES}}
        (directory / POLICY_FILE).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return manifest

    @classmethod
    def load(cls, directory):
        import numpy as np
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression

        directory = Path(directory).resolve(strict=True)
        manifest = json.loads((directory / POLICY_FILE).read_text(encoding="utf-8"))
        raw = (directory / "tfidf_model.json").read_bytes()
        if sha256(raw).hexdigest() != manifest["tfidf_model_sha256"]:
            raise ValueError("the frozen TF-IDF model does not match its policy hash")
        model = json.loads(raw)
        vectorizer = TfidfVectorizer(analyzer="char", ngram_range=NGRAMS, preprocessor=normalize, vocabulary=model["vocabulary"])
        vectorizer.idf_ = np.asarray(model["idf"], dtype=float)
        classifier = LogisticRegression()
        classifier.classes_ = np.array([False, True])
        classifier.coef_ = np.asarray([model["coef"]], dtype=float)
        classifier.intercept_ = np.asarray([model["intercept"]], dtype=float)
        return cls(vectorizer, classifier, float(manifest["cutoff"]), manifest)


def fit_policy(train, calibration, test, labels_path, label_provenance):
    """Fit on train, choose the cutoff on calibration, report the untouched test days."""
    vectorizer, classifier = fit_char_model(train)
    draft = ReviewPolicy(vectorizer, classifier, 1.0, {})
    calibration_rules = [bool(matched_terms(r["title"], r["body"])) for r in calibration]
    chosen = choose_cutoff(calibration, calibration_rules, draft.probabilities(calibration))
    policy = ReviewPolicy(vectorizer, classifier, chosen["cutoff"], {})
    results = {}
    for name, rows in (("calibration", calibration), ("test", test)):
        if not rows:
            continue
        decisions = policy.assess(rows)
        results[name] = {
            "rules_only": review_score(rows, ["sinhala_terms" in d["reasons"] for d in decisions]),
            "policy": review_score(rows, [d["review"] for d in decisions]),
        }
    policy.manifest = {
        "policy": "sinhala_terms OR char_tfidf >= cutoff (review queue, not publication)",
        "reading_budget_per_day": READING_BUDGET_PER_DAY, "cutoff_selection": chosen,
        "labels_sha256": sha256(Path(labels_path).read_bytes()).hexdigest(),
        "label_provenance": dict(Counter(label_provenance)),
        "splits": {name: {"articles": len(rows), "dates": sorted({r["published_at"][:10] for r in rows}),
                          "keep": sum(r["label"] == "KEEP" for r in rows)}
                   for name, rows in (("train", train), ("calibration", calibration), ("test", test))},
        "results": results,
    }
    return policy
