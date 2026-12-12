"""Context the editor uses beyond the article itself: what already went out, and what else came in today.

Similarity uses the small local embedding model. History is the stories the edition carried on
earlier days, so a story that went out last week looks like a repeat, and a second paper's copy of
a story the pipeline already includes looks like a duplicate.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date
import re

import numpy as np

from . import embed

FIGURE = re.compile(r'\d[\d,]*(?:\.\d+)?')


def figures(text: str) -> set[str]:
    """Figures that identify a statistic: '7,255', '15.3', not years or single digits."""
    out = set()
    for raw in FIGURE.findall(str(text or '')):
        value = raw.replace(',', '').rstrip('.')
        if len(value.replace('.', '')) < 2 or re.fullmatch(r'20[0-3]\d', value):
            continue
        out.add(value)
    return out

MODEL = 'bge-small'
HISTORY_DAYS = 14


def _days_between(a: str, b: str) -> int:
    return (date.fromisoformat(a) - date.fromisoformat(b)).days


def add_context(rows: list[dict], history: list[dict] | None = None, name: str = MODEL) -> list[dict]:
    """Add ctx_* numeric fields in place.

    history: labelled rows from earlier days (defaults to the labelled rows within `rows`).
    Rows of a day only see history from strictly earlier days.
    """
    history = rows if history is None else history
    sent = [h for h in history if h.get('label_include')]
    vec_rows = embed.encode([embed.article_text(r) for r in rows], name)
    vec_sent = embed.encode([embed.article_text(h) for h in sent], name) if sent else np.zeros((0, vec_rows.shape[1]))
    sent_days = np.array([h['day'] for h in sent])
    by_day = defaultdict(list)
    for i, r in enumerate(rows):
        by_day[r['day']].append(i)
    for day, idx in by_day.items():
        v = vec_rows[idx]
        # Earlier editions within HISTORY_DAYS.
        if len(sent):
            mask = np.array([0 < _days_between(day, d) <= HISTORY_DAYS for d in sent_days])
        else:
            mask = np.zeros(0, dtype=bool)
        if mask.any():
            sims = v @ vec_sent[mask].T
            best = sims.argmax(1)
            best_days = sent_days[mask][best]
            best_sent = [sent[j] for j in np.flatnonzero(mask)[best]]
            hist_max = sims.max(1)
            hist_n = (sims > 0.85).sum(1)
        else:
            hist_max = np.zeros(len(idx))
            hist_n = np.zeros(len(idx))
            best_days = [day] * len(idx)
            best_sent = [None] * len(idx)
        # Same-day articles.
        same = v @ v.T
        np.fill_diagonal(same, -1)
        incl = np.array([rows[i]['pipeline_decision'] == 'INCLUDE' for i in idx])
        for k, i in enumerate(idx):
            r = rows[i]
            r['ctx_hist_max_sim'] = float(hist_max[k])
            r['ctx_hist_n_close'] = min(float(hist_n[k]), 5.0) / 5
            r['ctx_hist_days'] = (float(_days_between(day, best_days[k])) if hist_max[k] > 0.8 else 30.0) / 30
            r['ctx_day_max_sim'] = float(same[k].max()) if len(idx) > 1 else 0.0
            r['ctx_day_n_close'] = min(float((same[k] > 0.85).sum()), 5.0) / 5
            r['ctx_day_max_sim_pipeline_include'] = float(same[k][incl].max()) if incl.any() else 0.0
            # A follow-up with new figures is news; the same figures again are a repeat.
            mine = figures(f"{r.get('headline', '')} {str(r.get('body') or '')[:600]}")
            near = best_sent[k]
            theirs = figures(f"{near.get('headline', '')} {str(near.get('body') or '')[:600]}") if near else set()
            shared = mine & theirs
            r['ctx_hist_shared_figures'] = min(len(shared), 5) / 5
            r['ctx_hist_new_figures'] = min(len(mine - theirs), 8) / 8
            r['ctx_hist_figure_overlap'] = len(shared) / len(mine) if mine else 0.0
            r['ctx_head_shared_figures'] = float(bool(figures(r.get('headline', '')) & theirs))
    return rows
