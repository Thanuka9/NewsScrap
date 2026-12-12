"""Offline model utilities for the isolated Sinhala benchmark."""

from hashlib import file_digest
import os
import random
from pathlib import Path


SINBERT_FILES = ("config.json", "vocab.json", "merges.txt", "tokenizer_config.json", "special_tokens_map.json", "model.safetensors")
RELEVANCE_LABELS = {0: "NOISE", 1: "KEEP"}


def fingerprint(directory, files):
    missing = [name for name in files if not (directory / name).is_file()]
    if missing:
        raise ValueError(f"local model directory is missing {', '.join(missing)}")
    hashes = {}
    for name in files:
        with (directory / name).open("rb") as handle:
            hashes[name] = file_digest(handle, "sha256").hexdigest()
    return hashes


def offline_torch(threads=1):
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    import torch

    torch.set_num_threads(threads)
    return torch


def tokenize_articles(tokenizer, rows):
    return tokenizer(
        [f"{row['title']}\n{row['body']}" for row in rows],
        padding=True, truncation=True, max_length=256, return_tensors="pt",
    )


# Full-text scoring as in English Stage A (config/intelligence/ml.yaml): the headline is one
# window, the body is split into overlapping 512-token windows spread across the article,
# window logits are averaged by token count, and softmax is applied once to the article logits.
FULL_TEXT = {"max_length": 512, "stride": 96, "headline_weight": 0.35, "body_weight": 0.65}


def spaced_indices(total, maximum):
    """Keep windows from the beginning, middle and end rather than only the first ones."""
    if total <= maximum:
        return list(range(total))
    if maximum == 1:
        return [0]
    return sorted({round(index * (total - 1) / (maximum - 1)) for index in range(maximum)})


def text_windows(tokenizer, text, max_chunks, scoring=FULL_TEXT):
    text = (text or "").strip()
    if not text:
        return []
    encoded = tokenizer(
        text, max_length=scoring["max_length"], stride=scoring["stride"], truncation=True,
        return_overflowing_tokens=True, padding=False,
    )
    return [
        {"input_ids": encoded["input_ids"][i], "attention_mask": encoded["attention_mask"][i]}
        for i in spaced_indices(len(encoded["input_ids"]), max_chunks)
    ]


def article_logits(model, tokenizer, rows, torch, body_chunks=None, scoring=FULL_TEXT):
    """Article logits; body_chunks None keeps the original 256-token title-and-opening input."""
    if body_chunks is None:
        return model(**tokenize_articles(tokenizer, rows)).logits
    articles = []
    for row in rows:
        sides = []
        for text, chunks, weight in (
            (row["title"], 1, scoring["headline_weight"]), (row["body"], body_chunks, scoring["body_weight"]),
        ):
            windows = text_windows(tokenizer, text, chunks, scoring)
            if not windows:
                continue
            batch = tokenizer.pad(windows, padding=True, return_tensors="pt")
            logits = model(**batch).logits
            tokens = torch.tensor([float(sum(window["attention_mask"])) for window in windows], dtype=logits.dtype)
            sides.append(((logits * (tokens / tokens.sum()).unsqueeze(-1)).sum(dim=0), weight))
        if not sides:
            raise ValueError(f"article {row.get('id', '')} has no usable text")
        total = sum(weight for _, weight in sides)
        articles.append(sum(value * (weight / total) for value, weight in sides))
    return torch.stack(articles)


def relevance_scores(model, tokenizer, rows, torch, body_chunks=None):
    model.eval()
    scores = []
    with torch.inference_mode():
        for i in range(0, len(rows), 8):
            logits = article_logits(model, tokenizer, rows[i:i + 8], torch, body_chunks)
            scores.extend(logits.softmax(dim=-1)[:, model.config.label2id["KEEP"]].tolist())
    return scores


def classify_sinbert(path, rows):
    root = path.resolve(strict=True)
    files = ["config.json", "tokenizer_config.json", "model.safetensors"]
    files.extend(["tokenizer.json"] if (root / "tokenizer.json").is_file() else ["vocab.json", "merges.txt"])
    if (root / "special_tokens_map.json").is_file():
        files.append("special_tokens_map.json")
    hashes = fingerprint(root, files)
    torch = offline_torch()
    from transformers import AutoConfig, AutoModelForSequenceClassification, AutoTokenizer

    config = AutoConfig.from_pretrained(root, local_files_only=True, trust_remote_code=False)
    if config.model_type != "roberta" or config.id2label != RELEVANCE_LABELS or config.label2id != {"NOISE": 0, "KEEP": 1}:
        raise ValueError("expected a locally fine-tuned SinBERT KEEP/NOISE checkpoint")
    tokenizer = AutoTokenizer.from_pretrained(root, local_files_only=True, trust_remote_code=False)
    model = AutoModelForSequenceClassification.from_pretrained(
        root, config=config, local_files_only=True, trust_remote_code=False, use_safetensors=True,
    ).cpu()
    body_chunks = getattr(config, "max_body_chunks", None)
    values = relevance_scores(model, tokenizer, rows, torch, body_chunks)
    scores = {row["id"]: value for row, value in zip(rows, values, strict=True)}
    return scores, {
        "model_directory": root.name, "file_sha256": hashes, "keep_threshold": getattr(config, "keep_threshold", 0.5),
        "max_body_chunks": body_chunks,
    }


def select_threshold(rows, probabilities, min_recall):
    """Choose a review cutoff on calibration data, with critical cases protected."""
    targets = [row["label"] == "KEEP" for row in rows]
    candidates = []
    for cut in (0.0, *(i / 40 for i in range(1, 40))):
        selected = [score >= cut for score in probabilities]
        pairs = list(zip(targets, selected, strict=True))
        tp = sum(keep and pred for keep, pred in pairs)
        recall = tp / sum(targets)
        misses = sum(row["critical"] and not pred for row, pred in zip(rows, selected, strict=True))
        if recall < min_recall or misses:
            continue
        count = sum(selected)
        candidates.append({
            "threshold": cut, "f1": 2 * tp / (count + sum(targets)), "recall": recall,
            "precision": tp / count if count else 0.0, "flagged": count, "critical_misses": misses,
        })
    return max(candidates, key=selection_key)


def selection_key(metric):
    return metric["f1"], metric["recall"], -abs(metric["threshold"] - 0.5)


def fine_tune_sinbert(
    path, train, test, epochs, destination, *, calibration=(), min_recall=0.0, trainable_layers=None,
    body_chunks=None, train_body_chunks=None, threads=1,
):
    """body_chunks None keeps the 256-token input; otherwise score full text with that many body windows."""
    if body_chunks is not None and train_body_chunks is None:
        train_body_chunks = min(body_chunks, 3)
    path = path.resolve(strict=True)
    hashes = fingerprint(path, SINBERT_FILES)
    torch = offline_torch(threads)
    from transformers import AutoConfig, AutoModelForSequenceClassification, AutoTokenizer

    config = AutoConfig.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    if config.model_type != "roberta" or config.id2label == RELEVANCE_LABELS:
        raise ValueError("provide a Sinhala RoBERTa base or news-category checkpoint for fine-tuning")
    config.id2label = RELEVANCE_LABELS
    config.label2id = {label: index for index, label in RELEVANCE_LABELS.items()}
    torch.manual_seed(0)
    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    model = AutoModelForSequenceClassification.from_pretrained(
        path, config=config, local_files_only=True, trust_remote_code=False,
        use_safetensors=True, ignore_mismatched_sizes=True,
    ).cpu()
    # Start relevance prediction from a fresh classification head even if the input had two labels.
    for layer in (model.classifier.dense, model.classifier.out_proj):
        layer.reset_parameters()
    if trainable_layers is not None:
        model.roberta.requires_grad_(False)
        if trainable_layers:
            for layer in model.roberta.encoder.layer[-trainable_layers:]:
                layer.requires_grad_(True)
    trainable = {name: parameter for name, parameter in model.named_parameters() if parameter.requires_grad}
    optimizer = torch.optim.AdamW(trainable.values(), lr=2e-5)
    counts = [sum(row["label"] == label for row in train) for label in RELEVANCE_LABELS.values()]
    weights = torch.tensor([len(train) / (2 * count) for count in counts])

    randomizer = random.Random(0)
    order = list(train)
    calibration_history = []
    best = best_weights = None
    for epoch in range(1, epochs + 1):
        model.train()
        if trainable_layers is not None:
            core = model.roberta
            core.eval()
            if trainable_layers:
                for layer in core.encoder.layer[-trainable_layers:]:
                    layer.train()
        losses = []
        randomizer.shuffle(order)
        for i in range(0, len(order), 4):
            batch = order[i:i + 4]
            target = torch.tensor([config.label2id[row["label"]] for row in batch])
            optimizer.zero_grad()
            logits = article_logits(model, tokenizer, batch, torch, train_body_chunks)
            loss = torch.nn.functional.cross_entropy(logits, target, weight=weights)
            loss.backward()
            optimizer.step()
            losses.append(loss.item())
        stats = {"epoch": epoch, "train_loss": sum(losses) / len(losses)}
        if calibration:
            stats.update(select_threshold(
                calibration, relevance_scores(model, tokenizer, calibration, torch, body_chunks), min_recall,
            ))
            if best is None or selection_key(stats) > selection_key(best):
                best = stats
                best_weights = {name: parameter.detach().clone() for name, parameter in trainable.items()}
        calibration_history.append(stats)
        print(f"SinBERT epoch {epoch}/{epochs}: {stats}", flush=True)

    if best_weights is not None:
        with torch.no_grad():
            for name, value in best_weights.items():
                trainable[name].copy_(value)
    threshold = best["threshold"] if best else 0.5
    model.config.keep_threshold = threshold
    if body_chunks is not None:
        model.config.max_body_chunks = body_chunks
        model.config.full_text_scoring = FULL_TEXT
    probabilities = relevance_scores(model, tokenizer, test, torch, body_chunks)
    destination = Path(destination)
    model.save_pretrained(destination, safe_serialization=True)
    tokenizer.save_pretrained(destination)
    return probabilities, {
        "base_directory": path.name, "file_sha256": hashes, "epochs": epochs, "checkpoint": destination.name,
        "trained_encoder_layers": trainable_layers if trainable_layers is not None else "all",
        "chosen_epoch": best["epoch"] if best else epochs, "keep_threshold": threshold,
        "input": {"full_text": FULL_TEXT, "train_body_chunks": train_body_chunks, "max_body_chunks": body_chunks}
        if body_chunks is not None else {"title_and_opening_tokens": 256},
        "torch_threads": threads,
        "min_calibration_keep_recall": min_recall if calibration else None, "epoch_results": calibration_history,
    }
