import json, sys, re
from pathlib import Path
day, keys, n = sys.argv[1], sys.argv[2].split('|'), int(sys.argv[3]) if len(sys.argv) > 3 else 70
a = json.loads(Path(f'data/processed/reports/{day}/window_1d/stakeholder_brief_v2_audit.json').read_text(encoding='utf-8'))['audit']
for r in a:
    if any(k.casefold() in r['headline'].casefold() for k in keys):
        body = ' '.join(str(r.get('body') or '').split())
        print(f"## [{r.get('source_name') or r.get('publisher')}] {r['headline']}\n   {' '.join(body.split()[:n])}\n")
