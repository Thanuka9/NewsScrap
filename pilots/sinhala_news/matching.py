"""Rank cross-language candidates for human review using local evidence."""

from datetime import date
import re

from .relevance import normalize


ALIASES = {
    "CBSL": ("ශ්‍රී ලංකා මහ බැංකුව", "මහ බැංකුව", "central bank of sri lanka", "cbsl"),
    "HNB": ("හැටන් නැෂනල් බැංකුව", "hatton national bank", "hnb"),
    "BOC": ("ලංකා බැංකුව", "bank of ceylon", "boc"),
    "IMF": ("ජාත්‍යන්තර මූල්‍ය අරමුදල", "international monetary fund", "imf"),
    "CSE": ("කොළඹ කොටස් හුවමාරුව", "colombo stock exchange", "cse"),
    "DFCC": ("dfcc",),
    "NDB": ("ndb", "national development bank", "ජාතික සංවර්ධන බැංකුව"),
    "CPC": ("ලංකා ඛනිජ තෙල් නීතිගත සංස්ථාව", "ඛනිජතෙල් නිතිගත සංස්ථාව", "ceylon petroleum corporation", "cpc"),
}


def signals(text):
    text = normalize(text)
    entities = set()
    for key, aliases in ALIASES.items():
        for alias in aliases:
            token = normalize(alias)
            if (re.search(rf"\b{re.escape(token)}\b", text) if token.isascii() else token in text):
                entities.add(key)
                break
    numerals = set(re.findall(r"(?<![\d.,])\d+(?:,\d{3})*(?:\.\d+)?", text))
    return entities, {value.replace(",", "") for value in numerals}


def evidence(sinhala, english):
    institutions, numbers = sinhala["signals"]
    other_institutions, other_numbers = english["signals"]
    left, right = sinhala["date"], english["date"]
    distance = abs((date.fromisoformat(left) - date.fromisoformat(right)).days) if left and right else None
    return {
        "shared_institutions": sorted(institutions & other_institutions),
        "shared_number_tokens": sorted(numbers & other_numbers),
        "publication_days_apart": distance,
    }


def rank(articles, events, encode=None, limit=5):
    english = [{"text": f"{row['headline']}\n{row['summary']}", "date": row["date"]} for row in events]
    sinhala = [{"text": f"{row['title']}\n{row['body']}", "date": row["published_at"][:10]} for row in articles]
    for row in english + sinhala:
        row["signals"] = signals(row["text"])
    vectors = encode([row["text"] for row in english + sinhala]) if encode else None
    output = {}
    for index, article in enumerate(sinhala):
        candidates = []
        for j, other in enumerate(english):
            review = evidence(article, other)
            if vectors is not None:
                review["cosine"] = round(float(vectors[len(english) + index] @ vectors[j]), 6)
            elif not (review["shared_institutions"] or review["shared_number_tokens"]):
                continue
            candidates.append({"english_id": events[j]["id"], **review})
        candidates.sort(key=lambda row: (
            -row.get("cosine", 0), -len(row["shared_institutions"]), -len(row["shared_number_tokens"]),
            row["publication_days_apart"] if row["publication_days_apart"] is not None else float("inf"), row["english_id"],
        ))
        output[articles[index]["id"]] = candidates[:limit]
    return output


def labse_encoder(path):
    """Use the approved Sentence Transformers LaBSE layout with existing dependencies."""
    import json

    from .models import fingerprint, offline_torch

    root = path.resolve(strict=True)
    files = ("config.json", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json",
             "model.safetensors", "1_Pooling/config.json", "2_Dense/config.json", "2_Dense/model.safetensors")
    hashes = fingerprint(root, files)
    pooling = json.loads((root / "1_Pooling/config.json").read_text(encoding="utf-8"))
    dense = json.loads((root / "2_Dense/config.json").read_text(encoding="utf-8"))
    if not pooling.get("pooling_mode_cls_token") or dense.get("activation_function") != "torch.nn.modules.activation.Tanh":
        raise ValueError("expected the LaBSE CLS pooling and Tanh projection")
    torch = offline_torch()
    from safetensors.torch import load_file
    from transformers import AutoModel, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(root, local_files_only=True, trust_remote_code=False)
    model = AutoModel.from_pretrained(root, local_files_only=True, trust_remote_code=False, use_safetensors=True).cpu().eval()
    projection = load_file(root / "2_Dense/model.safetensors", device="cpu")
    weight, bias = projection["linear.weight"], projection["linear.bias"]

    def encode(texts):
        batches = []
        with torch.inference_mode():
            for i in range(0, len(texts), 8):
                tokens = tokenizer(texts[i:i + 8], padding=True, truncation=True, max_length=256, return_tensors="pt")
                cls = model(**tokens).last_hidden_state[:, 0]
                projected = torch.nn.functional.linear(cls, weight, bias).tanh()
                batches.append(torch.nn.functional.normalize(projected).numpy())
        import numpy as np

        return np.concatenate(batches)

    return encode, {"method": "labse", "model_directory": root.name, "file_sha256": hashes}
