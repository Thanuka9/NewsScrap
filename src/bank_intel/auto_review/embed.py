"""Local sentence embeddings (Hugging Face transformers on CPU), cached by text hash."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np

CACHE = Path('data/processed/auto_review/embeddings')
# Pinned snapshots, loaded from the local cache only. 9 Dec 2026: an unpinned download of
# ProsusAI/finbert moved the cache's 'main' to a snapshot without pytorch_model.bin, and the
# pipeline's FinBERT (use_safetensors: false, local files only) could no longer load.
MODELS = {
    'bge-small': ('BAAI/bge-small-en-v1.5', 'cls', '5c38ec7c405ec4b44b94cc5a9bb96e735b38267a'),
    'bge-base': ('BAAI/bge-base-en-v1.5', 'cls', 'a5beb1e3e68b9ab74eb54cfd186867f64f240e1a'),
    'finbert': ('ProsusAI/finbert', 'mean', '4556d13015211d73dccd3fdd39d39232506f3e43'),
}
MAX_TOKENS = 320


def article_text(row: dict) -> str:
    return f"{row.get('headline', '')}. {row.get('body', '')}".strip()


def text_key(text: str) -> str:
    return hashlib.sha1(text.encode('utf-8')).hexdigest()


def cache_path(name: str) -> Path:
    return CACHE / f'{name}.npz'


def load_cache(name: str) -> dict[str, np.ndarray]:
    path = cache_path(name)
    if not path.exists():
        return {}
    data = np.load(path)
    return dict(zip(data['keys'].tolist(), data['vectors']))


def save_cache(name: str, cache: dict[str, np.ndarray]) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    keys = sorted(cache)
    tmp = cache_path(name).with_suffix('.tmp.npz')
    np.savez_compressed(tmp, keys=np.array(keys), vectors=np.stack([cache[k] for k in keys]).astype(np.float32))
    tmp.replace(cache_path(name))


def encode(texts: list[str], name: str, batch_size: int = 32, progress=None) -> np.ndarray:
    """Embed texts with the named local model, reusing and extending the on-disk cache."""
    import torch
    from transformers import AutoModel, AutoTokenizer

    cache = load_cache(name)
    keys = [text_key(t) for t in texts]
    todo = sorted({k: t for k, t in zip(keys, texts) if k not in cache}.items())
    if todo:
        repo, pooling, revision = MODELS[name]
        tokenizer = AutoTokenizer.from_pretrained(repo, revision=revision, local_files_only=True)
        model = AutoModel.from_pretrained(repo, revision=revision, local_files_only=True).eval()
        torch.set_num_threads(max(1, (torch.get_num_threads() or 1)))
        with torch.inference_mode():
            for start in range(0, len(todo), batch_size):
                chunk = todo[start:start + batch_size]
                batch = tokenizer([t for _, t in chunk], padding=True, truncation=True,
                                  max_length=MAX_TOKENS, return_tensors='pt')
                hidden = model(**batch).last_hidden_state
                if pooling == 'cls':
                    vec = hidden[:, 0]
                else:
                    mask = batch['attention_mask'].unsqueeze(-1).float()
                    vec = (hidden * mask).sum(1) / mask.sum(1)
                vec = torch.nn.functional.normalize(vec, dim=-1).numpy()
                for (key, _), v in zip(chunk, vec):
                    cache[key] = v
                if progress and (start // batch_size) % 20 == 0:
                    progress(start + len(chunk), len(todo))
                if (start // batch_size) % 100 == 99:
                    save_cache(name, cache)
        save_cache(name, cache)
    return np.stack([cache[k] for k in keys])
