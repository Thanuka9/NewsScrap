"""Test methods that support FinBERT's keep/drop decision, on days the live model never saw.

    python scripts/evaluate_stage_a_support.py [--dataset DIR] [--fit-from 2026-11-12]

FinBERT stays the base. Each add-on is judged by whether it helps it:
  - k-NN: the editor's decisions on the most similar earlier articles (FinBERT's own vectors);
  - TF-IDF + logistic regression: word and phrase evidence ('SRR', 'debenture', 'Fitch');
  - blends of FinBERT with each, and stackers (logistic regression, gradient boosting)
    that combine all signals with the publisher.
k-NN and TF-IDF only learn from days before the day they score, as they would in production
(each signed edition is added the same day). Weights, k and cut-offs are chosen on the fit days
(after the live model's training and epoch-selection days); the last three days are the test.
A method is recommended only if it finds at least as many of the editor's stories as FinBERT
alone, with a better F1 (the weekly retrain's deployment rule).
"""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'scripts')]
csv.field_size_limit(10 ** 8)
OUT = ROOT / 'data/review/stage_a_support'
CUTS = [round(0.10 + 0.025 * i, 3) for i in range(33)]  # 0.10 .. 0.90


def load_rows(dataset: Path) -> list[dict]:
    rows = []
    for split in ('train', 'validation', 'test'):
        with (dataset / f'{split}.csv').open(encoding='utf-8-sig') as stream:
            rows += list(csv.DictReader(stream))
    for r in rows:
        r['day'] = str(r.get('edition_date') or r.get('published_at') or '')[:10]
        r['y'] = int(r['target_relevance_label'] == 'KEEP')
    return rows


def score_with_vectors(rows: list[dict], model_path: str, cache: Path, log=print) -> tuple[np.ndarray, np.ndarray]:
    """FinBERT keep probability and the fine-tuned model's [CLS] vector (mean over chunks)."""
    if cache.is_file():
        saved = np.load(cache, allow_pickle=True)
        if list(saved['ids']) == [r['dataset_row_id'] for r in rows]:
            return saved['prob'], saved['vec']
    import yaml
    from bank_intel.intelligence.relevance_engine import SupervisoryRelevanceEngine
    config = yaml.safe_load((ROOT / 'config/intelligence/ml.yaml').read_text(encoding='utf-8'))
    stage_a = dict(config['supervisory_relevance']['stage_a'], model_path=model_path)
    engine = SupervisoryRelevanceEngine(config={**config, 'supervisory_relevance': stage_a})
    engine._ensure_loaded()
    captured = []
    engine._model.base_model.register_forward_hook(
        lambda module, inputs, output: captured.append(output[0][:, 0, :].detach().cpu().numpy()[0]))
    probs, vecs = [], []
    for i, r in enumerate(rows):
        captured.clear()
        result = engine.analyse(headline=r['headline'], article_text=r['article_text'])
        confidence = float(result.confidence or 0)
        probs.append(confidence if str(result.predicted_label).upper() == 'KEEP' else 1 - confidence)
        vec = np.mean(captured, axis=0) if captured else np.zeros(engine._model.config.hidden_size)
        vecs.append(vec / (np.linalg.norm(vec) or 1.0))
        if i % 200 == 0:
            log(f'scored {i}/{len(rows)}')
    prob, vec = np.array(probs), np.vstack(vecs)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez(cache, ids=np.array([r['dataset_row_id'] for r in rows], dtype=object), prob=prob, vec=vec)
    return prob, vec


def knn_scores(vec, y, days, target_idx, k):
    """Similarity-weighted share of KEEP among the k nearest articles from strictly earlier days."""
    out = np.zeros(len(target_idx))
    for j, i in enumerate(target_idx):
        memory = np.where(days < days[i])[0]
        sims = vec[memory] @ vec[i]
        top = np.argsort(-sims)[:k]
        w = np.clip(sims[top], 0, None) ** 4
        out[j] = float((w * y[memory][top]).sum() / w.sum()) if w.sum() > 0 else float(y[memory].mean())
    return out


def tfidf_scores(texts, y, days, target_idx):
    """Word/phrase model refit for each scored day on all earlier days."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    out = np.zeros(len(target_idx))
    for day in sorted(set(days[target_idx])):
        memory = np.where(days < day)[0]
        vect = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=60000)
        model = LogisticRegression(C=2.0, class_weight='balanced', max_iter=3000)
        model.fit(vect.fit_transform(texts[memory]), y[memory])
        here = [j for j, i in enumerate(target_idx) if days[i] == day]
        out[here] = model.predict_proba(vect.transform(texts[target_idx[here]]))[:, 1]
    return out


def metrics(y, p, cut):
    keep = p >= cut
    tp = int((keep & (y == 1)).sum()); fp = int((keep & (y == 0)).sum()); fn = int((~keep & (y == 1)).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {'cut': cut, 'recall': round(recall, 4), 'precision': round(precision, 4), 'f1': round(f1, 4), 'kept': tp + fp, 'missed': fn}


def best_cut(y, p, min_recall):
    rows = [metrics(y, p, c) for c in CUTS]
    allowed = [r for r in rows if r['recall'] >= min_recall] or rows
    return max(allowed, key=lambda r: (r['f1'], r['cut']))['cut']


def main() -> None:
    from retrain_models import live_stage_a
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--dataset', type=Path, default=ROOT / 'data/training/datasets/supervisory_relevance_auto_20261202_stage_a')
    p.add_argument('--fit-from', default='2026-11-12', help='first day after the live model’s training and epoch selection')
    p.add_argument('--model', default=None, help='Stage A model (default: the live one)')
    a = p.parse_args()
    from keep_awake import stay_awake
    stay_awake(True)
    log = lambda m: print(m, flush=True)
    rows = load_rows(a.dataset)
    model = a.model or live_stage_a()
    prob, vec = score_with_vectors(rows, model, OUT / f'cache_{Path(model).parent.name}_{a.dataset.name}.npz', log)
    y = np.array([r['y'] for r in rows]); days = np.array([r['day'] for r in rows])
    texts = np.array([(r['headline'] + ' . ') * 2 + r['article_text'][:2000] for r in rows])
    publisher = np.array([r['source_name'] for r in rows])
    test_days = sorted({r['day'] for r in rows if r['split'] == 'test'})
    fit_idx = np.where((days >= a.fit_from) & (days < test_days[0]))[0]
    test_idx = np.where(days >= test_days[0])[0]
    target = np.concatenate([fit_idx, test_idx]); nf = len(fit_idx)
    log(f'fit days {sorted(set(days[fit_idx]))} ({nf} articles); test days {test_days} ({len(test_idx)} articles)')

    signals = {'finbert': prob[target]}
    for k in (5, 10, 20, 40):
        signals[f'knn{k}'] = knn_scores(vec, y, days, target, k)
    signals['tfidf'] = tfidf_scores(texts, y, days, target)
    yf, yt = y[fit_idx], y[test_idx]
    live_fit_recall = metrics(yf, signals['finbert'][:nf], 0.5)['recall']
    live_test = metrics(yt, signals['finbert'][nf:], 0.5)

    candidates = {}
    def add(name, s, cut=None):
        cut = best_cut(yf, s[:nf], live_fit_recall) if cut is None else cut
        candidates[name] = {'fit': metrics(yf, s[:nf], cut), 'test': metrics(yt, s[nf:], cut)}
    add('FinBERT alone (deployed, cut 0.5)', signals['finbert'], 0.5)
    add('FinBERT alone (tuned cut)', signals['finbert'])
    best_knn = max((f'knn{k}' for k in (5, 10, 20, 40)),
                   key=lambda n: metrics(yf, signals[n][:nf], best_cut(yf, signals[n][:nf], live_fit_recall))['f1'])
    add(f'k-NN alone ({best_knn})', signals[best_knn])
    add('TF-IDF alone', signals['tfidf'])
    for other in (best_knn, 'tfidf'):
        best = None
        for w in np.arange(0.1, 1.0, 0.1):
            s = w * signals['finbert'] + (1 - w) * signals[other]
            m = metrics(yf, s[:nf], best_cut(yf, s[:nf], live_fit_recall))
            if best is None or m['f1'] > best[0]['f1']:
                best = (m, w, s)
        add(f'FinBERT + {other} (weight {best[1]:.1f} FinBERT)', best[2])
    best = None
    for w1 in np.arange(0.2, 0.9, 0.1):
        for w2 in np.arange(0.0, 1.0 - w1 + 1e-9, 0.1):
            s = w1 * signals['finbert'] + w2 * signals[best_knn] + (1 - w1 - w2) * signals['tfidf']
            m = metrics(yf, s[:nf], best_cut(yf, s[:nf], live_fit_recall))
            if best is None or m['f1'] > best[0]['f1']:
                best = (m, (round(w1, 1), round(w2, 1)), s)
    add(f'FinBERT + {best_knn} + TF-IDF (weights {best[1]})', best[2])

    # Stackers: learned on the fit days, with the publisher as a feature.
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    pubs = sorted(set(publisher[target]))
    X = np.column_stack([signals['finbert'], signals[best_knn], signals['knn40'], signals['tfidf']] +
                        [(publisher[target] == p_).astype(float) for p_ in pubs])
    for name, stacker in (('Stacker: logistic regression', LogisticRegression(C=0.5, class_weight='balanced', max_iter=3000)),
                        ('Stacker: gradient boosting', HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200,
                                                                                         class_weight='balanced', random_state=42))):
        # Out-of-fold scores on the fit days choose the cut-off honestly.
        oof = np.zeros(nf)
        fit_days = sorted(set(days[fit_idx]))
        for d in fit_days:
            hold = days[fit_idx] == d
            stacker.fit(X[:nf][~hold], yf[~hold]); oof[hold] = stacker.predict_proba(X[:nf][hold])[:, 1]
        stacker.fit(X[:nf], yf)
        add(name, np.concatenate([oof, stacker.predict_proba(X[nf:])[:, 1]]))

    rec = [n for n, c in candidates.items() if n != 'FinBERT alone (deployed, cut 0.5)'
           and c['test']['recall'] >= live_test['recall'] and c['test']['f1'] > live_test['f1']]
    report = {'created': datetime.now().isoformat(timespec='seconds'), 'model': model, 'dataset': str(a.dataset.relative_to(ROOT)),
              'fit_days': sorted(set(days[fit_idx])), 'test_days': test_days, 'test_rows': int(len(test_idx)),
              'test_keep': int(yt.sum()), 'live': live_test, 'candidates': candidates,
              'better_than_live': sorted(rec, key=lambda n: -candidates[n]['test']['f1'])}
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{datetime.now():%Y%m%d_%H%M}.json"
    path.write_text(json.dumps(report, indent=1), encoding='utf-8')
    log(f"Test: {len(test_idx)} articles, {int(yt.sum())} kept by the editor")
    for n, c in sorted(candidates.items(), key=lambda x: -x[1]['test']['f1']):
        t = c['test']
        log(f"{n[:58]:58} cut {t['cut']:.3f} | R {t['recall']:.3f} P {t['precision']:.3f} F1 {t['f1']:.3f} missed {t['missed']:3d} kept {t['kept']}")
    log('BETTER THAN FINBERT ALONE: ' + (', '.join(report['better_than_live']) or 'none'))
    log(f'report: {path.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
