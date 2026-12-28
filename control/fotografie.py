#!/usr/bin/env python3
"""Fotografia amprentei digitale și delta între două fotografii, v1.0 (2026-12-28).
  python3 control/fotografie.py creeaza RAPORT.json SERVICII.json SESIUNE IESIRE.json
  python3 control/fotografie.py delta VECHE.json NOUA.json [--json delta.json]
Delta: ADDED / REMOVED / MODIFIED / UNCHANGED pentru valori, relații, servicii și suprafețe."""
import hashlib, json, sys, time
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def plat(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from plat(v, f'{p}.{k}' if p else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            c = next((str(v[k]) for k in ('id', 'nume', 'titlu') if v.get(k)), str(i)) if isinstance(v, dict) else str(v) if not isinstance(v, list) else str(i)
            yield from plat(v, f'{p}[{c}]') if isinstance(v, (dict, list)) else [(f'{p}[{c}]', v)]
    else: yield p, o
def creeaza(rap, serv, ses, out):
    f = lambda n: json.loads((R / 'identitate' / n).read_text(encoding='utf8'))
    m = f('aiventure-identity.json'); r = json.loads(Path(rap).read_text()); s = json.loads(Path(serv).read_text())
    d = {'_meta': {'obiect': 'Amprenta digitală a firmei', 'entitate': {'tip': 'CUI', 'valoare': m['firma']['cui'], 'denumire': m['firma']['denumire_legala'], 'caen_principal': m['firma']['caen_principal']},
                   'sesiune': ses, 'citita_la_utc': r['data'], 'format': '1.0', 'limite': 'Suprafețele sunt identificate prin URL și SHA-256 al răspunsului citit; conținutul paginilor nu este inclus. Paginile cu părți dinamice pot avea altă amprentă la o nouă citire. NEVERIFICABIL nu înseamnă absent.'},
         'master': m, 'relatii': f('aiventure-relatii.json')['relatii'], 'istoric': f('aiventure-istoric.json')['valori'],
         'servicii': [{k: x.get(k) for k in ('id', 'nume', 'pret_lei', 'recurenta', 'url')} for x in s['servicii']],
         'control': {k: r[k] for k in ('pagini', 'total', 'valori_observate', 'rezultate')}, 'suprafete': r['suprafete']}
    Path(out).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf8')
def delta(a, b):
    A, B = (json.loads(Path(x).read_text(encoding='utf8')) for x in (a, b)); ea, eb = A['_meta']['entitate']['valoare'], B['_meta']['entitate']['valoare']
    if ea != eb: sys.exit(f'Entități diferite: CUI {ea} și {eb}')
    out = {'entitate': ea, 'de_la': A['_meta']['sesiune'], 'la': B['_meta']['sesiune'], 'sectiuni': {}}
    for sec in ('master', 'relatii', 'servicii', 'suprafete'):
        if sec not in A or sec not in B: out['sectiuni'][sec] = 'necomparabil: lipsește dintr-o fotografie'; continue
        x, y = ({s['url']: s['http'] for s in D[sec]} if sec == 'suprafete' else dict(plat(D[sec])) for D in (A, B))
        x, y = ({k: v for k, v in z.items() if not k.startswith('_meta')} for z in (x, y))
        out['sectiuni'][sec] = {'ADDED': {k: y[k] for k in y if k not in x}, 'REMOVED': {k: x[k] for k in x if k not in y}, 'MODIFIED': {k: [x[k], y[k]] for k in x if k in y and x[k] != y[k]}, 'UNCHANGED': sum(1 for k in x if k in y and x[k] == y[k])}
    if 'suprafete' in A and 'suprafete' in B:
        h = [{s['url']: s['sha256'] for s in D['suprafete']} for D in (A, B)]; out['pagini_cu_alta_amprenta'] = sum(1 for u in h[0] if h[0][u] and h[1].get(u) and h[0][u] != h[1][u])
    return out
if __name__ == '__main__':
    if sys.argv[1] == 'creeaza': creeaza(*sys.argv[2:6])
    else:
        d = delta(*sys.argv[2:4])
        for s, v in d['sectiuni'].items(): print(s, v if isinstance(v, str) else {k: len(x) if isinstance(x, dict) else x for k, x in v.items()})
        if '--json' in sys.argv: Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps(d, ensure_ascii=False, indent=1))
