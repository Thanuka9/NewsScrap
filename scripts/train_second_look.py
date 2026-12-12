"""Train the second-look word model on every edition day with the editor's decisions.

    python scripts/train_second_look.py [--dataset DIR]

Reads the latest editorial Stage A dataset (train, validation and test: all labelled days),
fits TF-IDF (words and two-word phrases) + balanced logistic regression, and saves it to the
path in config/intelligence/ml.yaml (second_look.model_path). The weekly retrain runs this after
the Stage A selection, so the model learns from each week's sent editions.
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
csv.field_size_limit(10 ** 8)


def latest_dataset() -> Path:
    found = sorted((ROOT / 'data/training/datasets').glob('supervisory_relevance_auto_*_stage_a'))
    found = [d for d in found if (d / 'train.csv').is_file()]
    if not found:
        raise SystemExit('No editorial Stage A dataset found.')
    return found[-1]


def train(dataset: Path, out: Path) -> dict:
    import joblib
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from bank_intel.publication.second_look import text_for
    rows = []
    for split in ('train', 'validation', 'test'):
        path = dataset / f'{split}.csv'
        if path.is_file():
            with path.open(encoding='utf-8-sig') as stream:
                rows += list(csv.DictReader(stream))
    labels = [int(r['target_relevance_label'] == 'KEEP') for r in rows]
    if len(rows) < 500 or sum(labels) < 100:
        raise SystemExit(f'Too few labelled articles to train ({len(rows)} rows, {sum(labels)} kept).')
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=60000)
    model = LogisticRegression(C=2.0, class_weight='balanced', max_iter=3000)
    model.fit(vectorizer.fit_transform([text_for(r) for r in rows]), labels)
    days = sorted({str(r.get('edition_date') or '')[:10] for r in rows if r.get('edition_date')})
    info = {'created': datetime.now().isoformat(timespec='seconds'), 'dataset': str(dataset.relative_to(ROOT)).replace('\\', '/'),
            'rows': len(rows), 'kept_by_editor': sum(labels), 'first_day': days[0] if days else '', 'last_day': days[-1] if days else ''}
    out.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({'vectorizer': vectorizer, 'model': model, **info}, out)
    (out.parent / 'metadata.json').write_text(json.dumps(info, indent=1), encoding='utf-8')
    return info


def main() -> None:
    from bank_intel.publication.second_look import settings, MODEL_FILE
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--dataset', type=Path, default=None)
    a = p.parse_args()
    out = ROOT / settings()['model_path'] / MODEL_FILE
    info = train(a.dataset or latest_dataset(), out)
    print(f"[SECOND LOOK] trained on {info['rows']} articles ({info['kept_by_editor']} kept), "
          f"{info['first_day']} to {info['last_day']} -> {out.relative_to(ROOT)}", flush=True)


if __name__ == '__main__':
    main()
