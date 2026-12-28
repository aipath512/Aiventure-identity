#!/usr/bin/env python3
"""Generează tabelul relațiilor din /ai/ pe baza masterului identitate/aiventure-relatii.json (v1.1, 2026-12-28).
Utilizare: python3 control/tabel_ai.py CALE/ai/index.html   Tabelul nu se editează manual: se schimbă masterul."""
import json, re, subprocess, sys
from html import escape
from pathlib import Path
START, STOP = '<!-- RELATII:START generat din aiventure-identity/identitate/aiventure-relatii.json; nu se editează aici -->', '<!-- RELATII:STOP -->'
D = Path(__file__).resolve().parent.parent / 'identitate'
_c = {}
def constatat():
    """Cardinalitatea constatată (A spre B), numărată din registre."""
    if _c: return _c
    m = json.loads((D / 'aiventure-identity.json').read_text(encoding='utf8')); r = m['referinte']
    g = json.loads(subprocess.run(['curl', '-sfL', '-m', '40', '--retry', '3', 'https://raw.githubusercontent.com/aipath512/aiventure/main/servicii-geo.json'], capture_output=True, text=True, check=True).stdout)['servicii']
    live = lambda l: sum(1 for x in l if x.get('stare') == 'live' and (x.get('url') or x.get('doi')))
    _c.update({'REL-000004': 1, 'REL-000007': 1, 'REL-000010': len(g), 'REL-000011': 1 if all(isinstance(x['pret_lei'], int) for x in g) else 0, 'REL-000012': 1, 'REL-000019': 1 if re.fullmatch(r'\d{4}', str(m['firma']['caen_principal'])) else 0,
               'REL-000013': live(r['directoare']), 'REL-000015': live(r['carti']), 'REL-000016': live(r['publicatii']), 'REL-000017': 1, 'REL-000018': live(r['comunicate_presa'])})
    return _c
def permis(n, c): lo, _, hi = c.partition('..'); return n >= int(lo) and (hi == '*' or n <= int(hi or lo))
def tabel():
    d = json.loads((Path(__file__).resolve().parent.parent / 'identitate' / 'aiventure-relatii.json').read_text(encoding='utf8'))
    r = sorted((x for x in d['relatii'] if x.get('afisare')), key=lambda x: x['afisare']['ordine'])
    k = constatat()
    out = [START, '<div style="overflow-x:auto"><table class="pr" aria-label="Relațiile dintre entitățile AiVenture"><thead><tr><th scope="col">Entitate A</th><th scope="col">Relație directă</th><th scope="col">Relație inversă</th><th scope="col">Entitate B</th><th scope="col">Permis: A → B</th><th scope="col">Permis: B → A</th><th scope="col">Constatat: A → B</th></tr></thead><tbody>']
    for x in r:
        a = x['afisare']; t = [a['a'], a['direct'], a['invers']]
        out.append('<tr>' + ''.join(f'<td>{escape(c)}</td>' for c in t) + f'<td><a href="{escape(a["href"])}">{escape(a["b"])}</a></td><td>{x["cardinalitate_a_spre_b"]}</td><td>{x["cardinalitate_b_spre_a"]}</td><td>{k[x["id"]]}</td></tr>')
    out += ['</tbody></table></div>', '<p class="muted">Permis = ce admite modelul: 1 = exact una; 1..* = una sau mai multe; 0..* = niciuna, una sau mai multe. Constatat = câte există acum în registrele AiVenture.</p>', STOP]
    return '\n'.join(out)
def bloc(s):
    m = re.search(re.escape(START) + '.*?' + re.escape(STOP), s, re.S); return m.group(0) if m else None
if __name__ == '__main__':
    f = Path(sys.argv[1]); s = f.read_text(encoding='utf8'); b = bloc(s)
    if not b: sys.exit('Marcajele RELATII lipsesc din pagină')
    n = s.replace(b, tabel())
    print('neschimbat' if n == s else 'actualizat')
    if n != s: f.write_text(n, encoding='utf8')
