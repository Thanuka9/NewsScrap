import csv, json, sys, re
sys.path.insert(0, 'src')
from pathlib import Path
from bank_intel.publication import identity as I
csv.field_size_limit(10**8)
if len(sys.argv) != 2:
    sys.exit('usage: repeat_check.py YYYY-MM-DD (after the sign script)')
day = sys.argv[1]
D = Path(f'data/processed/reports/{day}/window_1d')
if not (D/'integrated_edition/current_revision.json').is_file():
    sys.exit(f'No integrated edition for {day}: the daily run has not built one.')
rev = Path(json.loads((D/'integrated_edition/current_revision.json').read_text(encoding='utf-8'))['manifest']).parent
pub = json.loads((rev/'publication_decisions.json').read_text(encoding='utf-8'))['articles']
audit = {a['source_url']: a for a in json.loads((D/'stakeholder_brief_v2_audit.json').read_text(encoding='utf-8'))['audit']}
signed_csv = D/'news_material_editorial_decisions.csv'
if not signed_csv.is_file():
    # 10 Dec 2026: run before signing, this crashed with FileNotFoundError.
    sys.exit(f'No signed decisions for {day} yet: run the sign script first, then repeat_check.py.')
signed = {r['source_url']: r for r in csv.DictReader(open(signed_csv, encoding='utf-8-sig'))}
sent = {}
for f in sorted(Path('data/processed/reports').glob('20*/window_1d/sent_events.json')):
    if f.parts[-3] >= day: continue
    d = json.loads(f.read_text(encoding='utf-8'))
    for e in (d.get('events') if isinstance(d, dict) else d):
        sent[e['headline']] = (f.parts[-3], (e.get('summary') or '') + ' ' + (e.get('reported_facts') or ''))
def figs(t): return {round(v, 2) for _, v in I.figures(t)}
for a in pub:
    url = a.get('source_url', '')
    s = signed.get(url, {})
    is_repeat = a.get('decision') == 'ALREADY_SENT' or 'sent on' in s.get('review_notes', '')
    if not is_repeat: continue
    art = audit.get(url, {})
    body = ' '.join(str(art.get('body') or '').split())[:1500]
    best = None
    for m in a.get('prior_match') or []:
        h = re.search(r'"(.*?)"', m)
        if h:
            for k, v in sent.items():
                if k.startswith(h.group(1)[:60]): best = (k, v); break
        if best: break
    if not best and s.get('review_notes'):
        best = ('(signed) ' + s['review_notes'], ('', ''))
    new = figs(art.get('headline', '') + ' ' + body) - figs(best[1][1] if best else '')
    print(f"{len(new):2d} new figs | {a.get('headline','')[:70]} | vs {best[0][:55] if best else '?'} {best[1][0] if best else ''}")
