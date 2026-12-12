"""Offline comparison against Sinhala editorial labels on a held-out set."""

import csv
from hashlib import sha256
from pathlib import Path

from .models import SINBERT_FILES, fine_tune_sinbert, fingerprint, offline_torch
from .relevance import matched_terms, normalize


def reviewed_rows(articles: list[dict], labels: Path) -> tuple[list[dict], list[dict], list[dict]]:
    by_id = {row["id"]: row for row in articles}
    splits = {"train": [], "calibration": [], "test": []}
    seen = set()
    with labels.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"id", "label", "event_group", "split", "critical"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("labels CSV must contain id, label, event_group, split and critical columns")
        for line, row in enumerate(reader, 2):
            label = (row["label"] or "").strip().upper()
            if not label or label == "UNSURE":
                continue
            key = (row["id"] or "").strip()
            split = (row["split"] or "").strip().lower()
            group = (row["event_group"] or "").strip().casefold()
            critical = (row["critical"] or "").strip().lower()
            if key in seen or key not in by_id or label not in {"KEEP", "NOISE"} or split not in splits or not group:
                raise ValueError(f"invalid or duplicate review label on line {line}")
            if critical not in {"", "yes", "no"} or (critical == "yes" and label != "KEEP"):
                raise ValueError(f"critical must be yes for a KEEP row, no, or blank on line {line}")
            seen.add(key)
            splits[split].append({**by_id[key], "label": label, "event_group": group, "critical": critical == "yes"})
    groups, texts = set(), set()
    latest = None
    for name, rows in splits.items():
        if not rows and name != "test":
            continue
        if {row["label"] for row in rows} != {"KEEP", "NOISE"}:
            raise ValueError(f"the {name} split needs reviewed KEEP and NOISE examples")
        row_groups = {row["event_group"] for row in rows}
        row_texts = {normalize(row["body"]) for row in rows}
        if groups & row_groups:
            raise ValueError("an event group occurs in more than one split")
        if texts & row_texts:
            raise ValueError("identical article text occurs in more than one split")
        days = [row["published_at"][:10] for row in rows]
        if latest and latest >= min(days):
            raise ValueError("train, calibration and test must have strictly increasing publication dates")
        latest = max(days)
        groups.update(row_groups)
        texts.update(row_texts)
    return splits["train"], splits["calibration"], splits["test"]


def char_model_probabilities(train, rows) -> list[float]:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from threadpoolctl import threadpool_limits

    model = make_pipeline(
        TfidfVectorizer(analyzer="char", ngram_range=(2, 5), max_features=50_000, preprocessor=normalize),
        LogisticRegression(class_weight="balanced", max_iter=500, random_state=0),
    )

    def text(row):
        return f"{row['title']}\n{row['body']}"

    with threadpool_limits(limits=1):
        model.fit([text(row) for row in train], [row["label"] == "KEEP" for row in train])
        return model.predict_proba([text(row) for row in rows])[:, 1].tolist()


def char_model_predictions(train, test) -> list[bool]:
    return [probability > 0.5 for probability in char_model_probabilities(train, test)]


def nsina_predictions(path: Path, business_id: int, test: list[dict]) -> tuple[list[bool], dict]:
    path = path.resolve(strict=True)
    hashes = fingerprint(path, SINBERT_FILES)
    torch = offline_torch()
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    model = AutoModelForSequenceClassification.from_pretrained(
        path, local_files_only=True, trust_remote_code=False, use_safetensors=True,
    ).cpu().eval()
    if model.config.num_labels != 4 or model.config.model_type != "roberta":
        raise ValueError("expected the four-category NSINA SinBERT checkpoint")
    predictions = []
    with torch.inference_mode():
        for start in range(0, len(test), 8):
            body = [row["body"] for row in test[start:start + 8]]
            tokens = tokenizer(body, max_length=256, truncation=True, padding=True, return_tensors="pt")
            predictions.extend(value == business_id for value in model(**tokens).logits.argmax(dim=-1).tolist())
    return predictions, {"model_directory": path.name, "file_sha256": hashes, "business_class_id": business_id}


def score(rows: list[tuple[dict, bool]]) -> dict:
    tp = sum(row["label"] == "KEEP" and guessed for row, guessed in rows)
    fp = sum(row["label"] == "NOISE" and guessed for row, guessed in rows)
    fn = sum(row["label"] == "KEEP" and not guessed for row, guessed in rows)
    tn = len(rows) - tp - fp - fn
    keep_groups = {row["event_group"] for row, _ in rows if row["label"] == "KEEP"}
    found_groups = {row["event_group"] for row, guessed in rows if row["label"] == "KEEP" and guessed}
    return {
        "true_positive": tp, "true_negative": tn, "false_positive": fp, "false_negative": fn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
        "keep_events": len(keep_groups), "keep_events_found": len(found_groups),
        "critical_articles": sum(row["critical"] for row, _ in rows),
        "critical_misses": sum(row["critical"] and not guessed for row, guessed in rows),
    }


def evaluate(
    articles: list[dict], labels: Path, model: Path | None = None, business_id: int | None = None,
    *, sinbert: Path | None = None, epochs: int = 2, destination: Path | None = None, trainable_layers=None,
    body_chunks: int | None = None, threads: int = 1,
) -> dict:
    if (model is None) != (business_id is None):
        raise ValueError("NSINA requires both a local model directory and a verified business class ID")
    train, calibration, test = reviewed_rows(articles, labels)
    if sinbert is not None and (not train or destination is None):
        raise ValueError("fine-tuning requires a reviewed training split and a pilot checkpoint directory")
    def term_prediction(row):
        return bool(matched_terms(row["title"], row["body"]))

    predictions = {"sinhala_terms": [term_prediction(row) for row in test]}
    term_calibration = score([(row, term_prediction(row)) for row in calibration]) if calibration else None
    if train:
        predictions["char_tfidf"] = char_model_predictions(train, test)
    model_details = None
    if model is not None:
        predictions["nsina_business_category"], model_details = nsina_predictions(model, business_id, test)
    sinbert_details = None
    sinbert_scores = None
    if sinbert is not None:
        sinbert_scores, sinbert_details = fine_tune_sinbert(
            sinbert, train, test, epochs, destination, calibration=calibration,
            min_recall=term_calibration["recall"] if term_calibration else 0.0, trainable_layers=trainable_layers,
            body_chunks=body_chunks, threads=threads,
        )
        threshold = sinbert_details["keep_threshold"]
        predictions["sinbert_financial_relevance"] = [probability >= threshold for probability in sinbert_scores]
        if threshold != 0.5:
            predictions["sinbert_at_0_5"] = [probability >= 0.5 for probability in sinbert_scores]

    def results(guesses):
        paired = list(zip(test, guesses, strict=True))
        return {
            "overall": score(paired),
            "by_publisher": {publisher: score([(row, guess) for row, guess in paired if row["publisher"] == publisher]) for publisher in sorted({row["publisher"] for row in test})},
            "errors": [
                {"id": row["id"], "title": row["title"], "url": row["url"], "label": row["label"], "critical": row["critical"], "sections": row["sections"]}
                for row, guess in paired if guess != (row["label"] == "KEEP")
            ],
        }

    return {
        "scope": "pilot only",
        "labels_sha256": sha256(labels.read_bytes()).hexdigest(),
        "train_articles": len(train), "test_articles": len(test),
        "calibration_articles": len(calibration), "rules_calibration": term_calibration,
        "publication_dates": {
            name: sorted({row["published_at"][:10] for row in rows})
            for name, rows in (("train", train), ("calibration", calibration), ("test", test))
        },
        "nsina_model": model_details,
        "sinbert_model": sinbert_details,
        "models": {name: results(guesses) for name, guesses in predictions.items()},
        "test_predictions": [
            {
                "id": row["id"], "title": row["title"], "url": row["url"], "publisher": row["publisher"],
                "published_at": row["published_at"], "sections": row["sections"],
                "label": row["label"], "critical": row["critical"], "event_group": row["event_group"],
                "sinbert_keep_score": sinbert_scores[i] if sinbert_scores is not None else None,
                "predictions": {name: "KEEP" if guesses[i] else "NOISE" for name, guesses in predictions.items()},
            }
            for i, row in enumerate(test)
        ],
    }
