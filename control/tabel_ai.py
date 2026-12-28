#!/usr/bin/env python3
"""Generează tabelul relațiilor din /ai/ pe baza masterului identitate/aiventure-relatii.json (v1.0, 2026-12-28).
Utilizare: python3 control/tabel_ai.py CALE/ai/index.html   Tabelul nu se editează manual: se schimbă masterul."""
import json, re, sys
from html import escape
from pathlib import Path
START, STOP = '<!-- RELATII:START generat din aiventure-identity/identitate/aiventure-relatii.json; nu se editează aici -->', '<!-- RELATII:STOP -->'
def tabel():
    d = json.loads((Path(__file__).resolve().parent.parent / 'identitate' / 'aiventure-relatii.json').read_text(encoding='utf8'))
    r = sorted((x for x in d['relatii'] if x.get('afisare')), key=lambda x: x['afisare']['ordine'])
    out = [START, '<div style="overflow-x:auto"><table class="pr" aria-label="Relațiile dintre entitățile AiVenture"><thead><tr><th scope="col">Entitate A</th><th scope="col">Relație directă</th><th scope="col">Relație inversă</th><th scope="col">Entitate B</th><th scope="col">Câte B are un A</th><th scope="col">Câte A are un B</th></tr></thead><tbody>']
    for x in r:
        a = x['afisare']; t = [a['a'], a['direct'], a['invers']]
        out.append('<tr>' + ''.join(f'<td>{escape(c)}</td>' for c in t) + f'<td><a href="{escape(a["href"])}">{escape(a["b"])}</a></td><td>{x["cardinalitate_a_spre_b"]}</td><td>{x["cardinalitate_b_spre_a"]}</td></tr>')
    out += ['</tbody></table></div>', '<p class="muted">1 = exact una · 1..* = una sau mai multe · 0..* = niciuna, una sau mai multe.</p>', STOP]
    return '\n'.join(out)
def bloc(s):
    m = re.search(re.escape(START) + '.*?' + re.escape(STOP), s, re.S); return m.group(0) if m else None
if __name__ == '__main__':
    f = Path(sys.argv[1]); s = f.read_text(encoding='utf8'); b = bloc(s)
    if not b: sys.exit('Marcajele RELATII lipsesc din pagină')
    n = s.replace(b, tabel())
    print('neschimbat' if n == s else 'actualizat')
    if n != s: f.write_text(n, encoding='utf8')
