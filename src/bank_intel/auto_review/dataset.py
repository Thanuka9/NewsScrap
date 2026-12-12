"""One row per article per edition day: the morning pipeline state and the final decision.

Features come from the first integrated revision of the day, before anyone
reviewed it. The label comes from the last revision, after the signed review
was applied, so it records what the edition actually carried.
"""
from __future__ import annotations

import csv
from datetime import date
import json
from pathlib import Path
import re

REPORTS = Path('data/processed/reports')
SECTIONS = ('KEY_BANKING_SUPERVISORY', 'BANKING_SECTOR_DEVELOPMENTS', 'OTHER_FINANCIAL_SECTOR',
            'MONETARY_MARKETS_EXTERNAL', 'MACRO_SYSTEMIC_CONTEXT')
TRACE_FIELDS = ('model_label_reported', 'model_operational_keep', 'model_stage_b_label', 'ml_action',
                'model_evidence_found', 'ranker_score', 'ranker_suggestion', 'importance')
BODY_CHARS = 1500


def url_key(url: str) -> str:
    url = re.sub(r'^https?://(www\.)?', '', str(url or '').strip().lower())
    return url.rstrip('/')


def revisions(day_dir: Path) -> list[Path]:
    folder = day_dir / 'integrated_edition' / 'revisions'
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.iterdir() if (p / 'publication_decisions.json').exists())


def load_articles(revision: Path) -> list[dict]:
    return json.loads((revision / 'publication_decisions.json').read_text(encoding='utf-8'))['articles']


def load_trace(revision: Path) -> dict[str, dict]:
    path = revision / 'article_decision_trace.csv'
    if not path.exists():
        return {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return {row['decision_id']: row for row in csv.DictReader(stream)}


def load_bodies(day_dir: Path) -> dict[str, str]:
    path = day_dir / 'stakeholder_brief_v2_audit.json'
    if not path.exists():
        return {}
    audit = json.loads(path.read_text(encoding='utf-8')).get('audit') or []
    return {url_key(a.get('source_url')): str(a.get('body') or a.get('summary') or '')[:BODY_CHARS] for a in audit}


def load_signed(day_dir: Path) -> dict[str, dict]:
    path = day_dir / 'news_material_editorial_decisions.csv'
    if not path.exists():
        return {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return {url_key(r['source_url']): r for r in csv.DictReader(stream) if r.get('review_decision')}


def morning_row(article: dict, trace: dict, body: str, day: str) -> dict:
    lag = ''
    try:
        lag = (date.fromisoformat(day) - date.fromisoformat(str(article.get('publication_date'))[:10])).days
    except ValueError:
        pass
    row = {
        'day': day,
        'decision_id': article.get('decision_id', ''),
        'article_id': article.get('article_id', ''),
        'source_url': article.get('source_url', ''),
        'source_name': article.get('source_name', ''),
        'headline': article.get('headline', ''),
        'body': body,
        'publication_lag_days': lag,
        'pipeline_decision': article.get('decision', ''),
        'pipeline_reason': article.get('decision_reason', ''),
        'pipeline_section': article.get('section', ''),
        'category': article.get('category', ''),
        'legacy_decision': article.get('legacy_decision', ''),
        'legacy_reason': article.get('legacy_reason', ''),
        'previous_send_status': article.get('previous_send_status', ''),
        'late_news_status': article.get('late_news_status', ''),
        'evidence_issues': ';'.join(article.get('evidence_issues') or []),
        'prior_match': ' | '.join(article.get('prior_match') or []),
        'has_event': int(bool(article.get('event_id'))),
    }
    for field in TRACE_FIELDS:
        row[field] = trace.get(field, '')
    return row


def morning_rows(day_dir: Path, revision: Path | None = None) -> list[dict]:
    """The unreviewed pipeline state of a day, as the shadow reviewer sees it."""
    revision = revision or revisions(day_dir)[0]
    trace = load_trace(revision)
    bodies = load_bodies(day_dir)
    day = day_dir.parent.name
    return [morning_row(a, trace.get(a.get('decision_id'), {}), bodies.get(url_key(a.get('source_url')), ''), day)
            for a in load_articles(revision)]


def labelled_day(day_dir: Path) -> list[dict]:
    revs = revisions(day_dir)
    if len(revs) < 2:
        return []
    final = {url_key(a.get('source_url')): a for a in load_articles(revs[-1])}
    if not any(a.get('reviewer') for a in final.values()):
        return []
    signed = load_signed(day_dir)
    rows = []
    for row in morning_rows(day_dir, revs[0]):
        key = url_key(row['source_url'])
        end = final.get(key)
        if end is None:
            continue
        row['final_decision'] = end.get('decision', '')
        row['final_section'] = end.get('section', '') if end.get('decision') == 'INCLUDE' else ''
        row['label_include'] = int(end.get('decision') == 'INCLUDE')
        row['signed'] = int(key in signed)
        row['signed_linked'] = int(bool(signed.get(key, {}).get('same_event_as')))
        rows.append(row)
    return rows


def labelled_days(root: Path | None = None) -> list[Path]:
    root = root or REPORTS
    days = []
    for day_dir in sorted(root.glob('20??-??-??/window_1d')):
        revs = revisions(day_dir)
        if len(revs) >= 2 and any(a.get('reviewer') for a in load_articles(revs[-1])):
            days.append(day_dir)
    return days


def build(root: Path | None = None) -> list[dict]:
    rows = []
    for day_dir in labelled_days(root):
        rows.extend(labelled_day(day_dir))
    return rows
