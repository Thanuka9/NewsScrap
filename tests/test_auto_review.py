"""Shadow auto-reviewer: dataset, context, thresholds and the agreement report on a synthetic tree."""
import csv
import hashlib
import json

import numpy as np
import pytest

from bank_intel.auto_review import context, dataset, embed, evaluate, model, shadow


def fake_encode(texts, name, **_):
    # Deterministic unit vectors: texts sharing their first word are near-identical.
    out = []
    for t in texts:
        seed = int(hashlib.sha1(t.split()[0].encode()).hexdigest()[:8], 16)
        v = np.random.default_rng(seed).normal(size=16)
        noise = np.random.default_rng(int(hashlib.sha1(t.encode()).hexdigest()[:8], 16)).normal(size=16) * 0.05
        v = v + noise
        out.append(v / np.linalg.norm(v))
    return np.array(out)


ARTICLES = [
    # headline, decision, reason, section, final decision, final section
    ('Bankrate CBSL holds policy rate', 'INCLUDE', 'RULE', 'MONETARY_MARKETS_EXTERNAL', 'INCLUDE', 'MONETARY_MARKETS_EXTERNAL'),
    ('Cricket team wins series', 'EXCLUDE', 'OUT_OF_SCOPE', '', 'EXCLUDE', ''),
    ('Lender profit rises at bank', 'REVIEW', 'SECOND_LOOK', 'BANKING_SECTOR_DEVELOPMENTS', 'INCLUDE', 'BANKING_SECTOR_DEVELOPMENTS'),
    ('Opinion on the economy', 'REVIEW', 'MACRO_CONTEXT_REVIEW', 'MACRO_SYSTEMIC_CONTEXT', 'EXCLUDE', ''),
]


def write_day(root, day, articles, reviewed=True):
    d = root / day / 'window_1d'
    revs = d / 'integrated_edition' / 'revisions'
    audit = []
    for n, final in enumerate(([False, True] if reviewed else [False])):
        rev = revs / f'{day.replace("-", "")}T0{n}0000_x'
        rev.mkdir(parents=True)
        items = []
        for i, (head, dec, reason, sec, fdec, fsec) in enumerate(articles):
            items.append({'decision_id': f'{day}-{i}', 'article_id': f'A{i}', 'source_url': f'https://x.lk/{day}/{i}',
                          'source_name': 'Daily FT', 'headline': head, 'publication_date': day,
                          'decision': fdec if final else dec, 'decision_reason': reason,
                          'section': fsec if final else sec, 'reviewer': 'Editor' if final else '',
                          'evidence_issues': [], 'prior_match': []})
        (rev / 'publication_decisions.json').write_text(json.dumps({'articles': items}), encoding='utf-8')
        with (rev / 'article_decision_trace.csv').open('w', encoding='utf-8-sig', newline='') as stream:
            w = csv.DictWriter(stream, fieldnames=['decision_id', 'model_operational_keep', 'ranker_score'])
            w.writeheader()
            for it in items:
                w.writerow({'decision_id': it['decision_id'], 'model_operational_keep': 'True', 'ranker_score': '0.5'})
    for i, a in enumerate(articles):
        audit.append({'source_url': f'https://x.lk/{day}/{i}', 'body': a[0] + ' body text'})
    (d / 'stakeholder_brief_v2_audit.json').write_text(json.dumps({'audit': audit}), encoding='utf-8')
    return d


@pytest.fixture
def tree(tmp_path, monkeypatch):
    root = tmp_path / 'reports'
    for day in ('2026-12-01', '2026-12-02', '2026-12-03'):
        write_day(root, day, ARTICLES)
    monkeypatch.setattr(dataset, 'REPORTS', root)
    monkeypatch.setattr(embed, 'encode', fake_encode)
    monkeypatch.setattr(shadow, 'ROOT_DIR', tmp_path / 'model')
    monkeypatch.setattr(shadow, 'MODEL_FILE', tmp_path / 'model' / 'model.pkl')
    monkeypatch.setattr(shadow, 'META_FILE', tmp_path / 'model' / 'model.json')
    monkeypatch.setattr(shadow, 'HISTORY', tmp_path / 'history.csv')
    return root


def test_dataset_takes_features_from_morning_and_labels_from_final(tree):
    rows = dataset.build(tree)
    assert len(rows) == 12
    review = [r for r in rows if r['headline'].startswith('Lender')][0]
    assert review['pipeline_decision'] == 'REVIEW' and review['label_include'] == 1
    assert review['final_section'] == 'BANKING_SECTOR_DEVELOPMENTS'
    assert review['body'].endswith('body text') and review['ranker_score'] == '0.5'


def test_unreviewed_day_is_not_labelled(tree):
    write_day(tree, '2026-12-04', ARTICLES, reviewed=False)
    assert [p.parent.name for p in dataset.labelled_days(tree)] == ['2026-12-01', '2026-12-02', '2026-12-03']
    assert len(dataset.morning_rows(tree / '2026-12-04' / 'window_1d')) == 4


def test_context_only_sees_earlier_editions(tree):
    rows = context.add_context(dataset.build(tree))
    first = [r for r in rows if r['day'] == '2026-12-01']
    later = [r for r in rows if r['day'] == '2026-12-02' and r['headline'].startswith('Bankrate')][0]
    assert all(r['ctx_hist_max_sim'] == 0 for r in first)
    assert later['ctx_hist_max_sim'] > 0.9 and later['ctx_hist_days'] == pytest.approx(1 / 30)


def test_structured_features_carry_pipeline_evidence():
    feats = model.structured({'pipeline_decision': 'ALREADY_SENT', 'pipeline_reason': 'SENT_EDITION_SAME_EVENT',
                              'prior_match': '2026-12-07: "x" (same publisher article under another URL)',
                              'evidence_issues': 'BOILERPLATE_LEAD', 'ranker_score': '', 'ctx_hist_max_sim': 0.93})
    assert feats['pipeline_decision=ALREADY_SENT'] == 1 and feats['issue=BOILERPLATE_LEAD'] == 1
    assert feats['prior_kind=same publisher article under another url'] == 1
    assert feats['ranker_missing'] == 1 and feats['ctx_hist_max_sim'] == 0.93


def test_thresholds_meet_precision_and_miss_targets():
    y = np.array([0] * 80 + [1] * 20)
    p = np.concatenate([np.linspace(0, 0.5, 80), np.linspace(0.4, 1, 20)])
    lo, hi = evaluate.choose_thresholds(y, p, precision=0.95, miss_rate=0.0)
    assert ((p < lo) & (y == 1)).sum() == 0
    assert y[p >= hi].mean() >= 0.95 and lo <= hi


def test_shadow_writes_decisions_and_scores_against_the_signed_review(tree, monkeypatch):
    write_day(tree, '2026-12-04', ARTICLES, reviewed=False)
    monkeypatch.setattr(evaluate, 'rolling', lambda rows, kind, first_test=0, log=None: (
        rows, np.array([0.9 if r['label_include'] else 0.1 for r in rows])))
    meta = shadow.train('text', log=lambda *_: None)
    assert meta['threshold'] > 0.1 and meta['day_count'] == 3
    path = shadow.shadow('2026-12-04')
    with path.open(encoding='utf-8-sig') as stream:
        decisions = list(csv.DictReader(stream))
    assert len(decisions) == 4 and {d['review_decision'] for d in decisions} <= {'INCLUDE', 'EXCLUDE'}
    # Not reviewed yet: nothing to score.
    assert shadow.report('2026-12-04') is None
    assert shadow.pending_reports() == ['2026-12-04']
    # The editor signs: replace the day with a reviewed one.
    import shutil
    shadow_csv = path.read_bytes()
    shutil.rmtree(tree / '2026-12-04')
    write_day(tree, '2026-12-04', ARTICLES, reviewed=True)
    (tree / '2026-12-04' / 'window_1d' / 'auto_review').mkdir()
    path.write_bytes(shadow_csv)
    result = shadow.report('2026-12-04')
    c = result['counts']
    assert c['articles'] == 4 and c['editor_includes'] == 2
    assert c['missed'] + c['agreed_includes'] == 2
    assert shadow.readiness()['days'] == 1 and shadow.readiness()['ready'] is False


def test_figures_separate_follow_ups_from_repeats():
    # Editor rule: a later report with new figures is news; the same figures again are a repeat.
    sent = context.figures('Reserves rise to USD 7,104 m in October 2026')
    repeat = context.figures('Official reserves at $7,104 million at end-October')
    follow_up = context.figures('Reserves rise 2.1% to USD 7,255 m in November from 7,104')
    assert sent == {'7104'} and repeat == {'7104'}
    assert follow_up - sent == {'7255', '2.1'}


def test_embedding_models_are_pinned_and_local_only():
    # 9 Dec 2026: an unpinned download moved the shared FinBERT cache pointer and broke the
    # pipeline's own FinBERT. The shadow reviewer may only read pinned local snapshots.
    import inspect
    assert all(len(revision) == 40 for _, _, revision in embed.MODELS.values())
    source = inspect.getsource(embed.encode)
    assert source.count('local_files_only=True') == 2 and source.count('revision=revision') == 2


def _sinhala_day(runs, day, labelled):
    from bank_intel.auto_review import sinhala
    run = runs / f'collection-{day}'
    run.mkdir(parents=True)
    articles, review = [], []
    for i in range(20):
        keep = i % 4 == 0
        title = ('බැංකු ණය පොලී අනුපාතය ' if keep else 'ක්‍රිකට් තරගය ජය ') + str(i)
        articles.append({'id': f'{day}-{i}', 'title': title, 'body': title * 5})
        review.append({'id': f'{day}-{i}', 'publisher': 'Lankadeepa', 'url': f'https://x/{day}/{i}', 'title': title,
                       'policy_review': 'yes' if keep else 'no', 'policy_reasons': 'sinhala_terms' if keep else '',
                       'tfidf_keep_score': '0.8' if keep else '0.1', 'terms': 'banking' if keep else '',
                       'label': ('KEEP' if keep else 'NOISE') if labelled else '',
                       'reviewer': 'Editor' if labelled else '', 'critical': ''})
    (run / 'articles.json').write_text(json.dumps(articles, ensure_ascii=False), encoding='utf-8')
    with (run / sinhala.Path('policy_review.csv')).open('w', encoding='utf-8-sig', newline='') as stream:
        w = csv.DictWriter(stream, fieldnames=list(review[0]))
        w.writeheader()
        w.writerows(review)
    with (runs / 'shadow_log.jsonl').open('a', encoding='utf-8') as stream:
        stream.write(json.dumps({'date': day, 'collection_run': run.name}) + '\n')


def test_sinhala_waits_for_editor_labels_then_trains_and_shadows(tmp_path, monkeypatch):
    from bank_intel.auto_review import sinhala
    runs = tmp_path / 'runs'
    monkeypatch.setattr(sinhala, 'RUNS', runs)
    monkeypatch.setattr(sinhala, 'MODEL_DIR', tmp_path / 'model')
    monkeypatch.setattr(sinhala, 'MODEL_FILE', tmp_path / 'model' / 'model.pkl')
    monkeypatch.setattr(sinhala, 'META_FILE', tmp_path / 'model' / 'model.json')
    monkeypatch.setattr(sinhala, 'MIN_LABELS', 60)
    monkeypatch.setattr(sinhala, 'MIN_KEEP', 10)
    _sinhala_day(runs, '2026-12-08', labelled=False)
    assert sinhala.status()['labels'] == 0 and not sinhala.status()['can_train']
    with pytest.raises(RuntimeError, match='Not enough editor labels'):
        sinhala.train()
    for day in ('2026-12-09', '2026-12-10', '2026-12-11', '2026-12-14'):
        _sinhala_day(runs, day, labelled=True)
    state = sinhala.status()
    assert state['labels'] == 80 and state['keep'] == 20 and state['can_train']
    meta = sinhala.train()
    assert meta['forward_recall'] >= 0.95
    path = sinhala.shadow('2026-12-08')
    with path.open(encoding='utf-8-sig') as stream:
        out = list(csv.DictReader(stream))
    assert len(out) == 20
    assert {r['decision'] for r in out if 'බැංකු' in r['title']} == {'KEEP'}
