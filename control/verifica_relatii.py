#!/usr/bin/env python3
"""Control al relațiilor AiVenture, v1.3 (2026-12-28). Citește paginile live și semnalează contradicțiile. Nu modifică nimic.
Utilizare: python3 control/verifica_relatii.py [--json raport.json] [--toate] [--fara-extern] [--fara-tabel]
--toate = toate paginile din sitemap-urile rețelei; --fara-extern = sare peste profilurile externe.   Cod de ieșire 1 dacă există contradicții."""
import hashlib, json, re, subprocess, sys, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
D = Path(__file__).resolve().parent.parent / 'identitate'
M = json.loads((D / 'aiventure-identity.json').read_text()); REL = json.loads((D / 'aiventure-relatii.json').read_text()); IST = json.loads((D / 'aiventure-istoric.json').read_text())
rap = []
def nota(rel, stare, ce): rap.append({'relatie': rel, 'stare': stare, 'detaliu': ce})
def get(u):
    if not u: return 'fără adresă', ''
    s = '&' if '?' in u else '?'
    if 'aiventure.ro' in u or any(d in u for d in M['retea']['domenii']): u = f'{u}{s}v={int(time.time())}'
    r = subprocess.run(['curl', '-sL', '-m', '40', '-A', 'Mozilla/5.0', '-w', '\n%{http_code}', u], capture_output=True)
    b, _, c = r.stdout.decode('utf8', 'ignore').rpartition('\n'); return c, b
def noduri(s):
    out = []
    def w(n):
        if isinstance(n, list): [w(x) for x in n]
        elif isinstance(n, dict): out.append(n); [w(x) for x in n.values()]
    for b in re.findall(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', s, re.S):
        try: w(json.loads(b))
        except ValueError: out.append({'@type': 'INVALID'})
    return out
# 1. structura
C = set(REL['_meta']['cardinalitati']); ids = set()
for r in REL['relatii']:
    ok = r['inverse'] and r['cardinalitate_a_spre_b'] in C and r['cardinalitate_b_spre_a'] in C and r['id'] not in ids; ids.add(r['id'])
    if not ok: nota(r['id'], 'CONTRADICTIE', 'relație incompletă sau id dublu')
# 2. o singură valoare, pe toate site-urile
f = M['firma']; tel = re.sub(r'\D', '', M['contact']['telefon'])
urls = [f'https://{d}/' for d in M['retea']['domenii']] + ['https://aiventure.ro/' + p for p in ('ai/', 'despre/', 'contact/', 'servicii-geo/', 'servicii-geo/geo-00/', 'servicii-geo/geo-01/', 'autor/dan-ionescu/')]
if '--toate' in sys.argv:
    for d in M['retea']['domenii']:
        c, s = get(f'https://{d}/sitemap.xml'); L = re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*(https?://[^<\]\s]+)', s)
        for x in [x for x in L if x.endswith('.xml')]: L += re.findall(r'<loc>\s*(?:<!\[CDATA\[)?\s*(https?://[^<\]\s]+)', get(x)[1])
        urls += [x.replace('&amp;', '&') for x in L if not x.endswith('.xml')]
    urls = list(dict.fromkeys(urls))
with ThreadPoolExecutor(10) as ex: P = dict(zip(urls, ex.map(get, urls)))
P = {u: (get(u) if v[0] in ('000', '429', '502', '503', '522', '524') else v) for u, v in P.items()}
def al_firmei(n): return f['cui'] in json.dumps([n.get(k) for k in ('taxID', 'vatID', 'identifier')], ensure_ascii=False) or str(n.get('@id', '')).endswith(('5thelement.ai/#organization', 'aiventure.ro/#organization'))
def lista(v): return v if isinstance(v, list) else [] if v is None else [v]
val = {k: {} for k in ('REL-000001', 'REL-000002', 'REL-000003', 'REL-000005', 'REL-000006', 'REL-000007')}
def pune(rel, v, u): val[rel].setdefault(str(v), set()).add(u)
citite = 0
for u, (c, s) in P.items():
    if c != '200': nota('REL-000009', 'NEVERIFICABIL', f'{u} răspunde {c}'); continue
    for x in (v for v in IST['valori'] if v['tip'] == 'corectie'):
        if x['cauta'] in s and '/dovezi/' not in u: nota('VALOARE-RETRASA', 'CONTRADICTIE', f"{x['proprietate']} {x['valoare']} pe {u}")
    citite += 1; N = noduri(s); idp = {n['@id']: n for n in N if n.get('@id') and n.get('name')}
    for n in N:
        if n.get('@type') == 'INVALID': nota('JSON-LD', 'CONTRADICTIE', f'{u}: JSON-LD invalid')
        if not al_firmei(n): continue
        for v in lista(n.get('taxID')): pune('REL-000001', re.sub(r'\D', '', str(v)), u)
        for v in lista(n.get('vatID')): pune('REL-000003', v, u)
        for v in lista(n.get('telephone')): pune('REL-000006', re.sub(r'\D', '', str(v)), u)
        for a in lista(n.get('address')):
            if isinstance(a, dict) and a.get('postalCode'): pune('REL-000005', a['postalCode'], u)
        for i in lista(n.get('identifier')):
            if isinstance(i, dict) and re.search('EUID', str(i.get('propertyID', '')) + str(i.get('name', ''))): pune('REL-000002', i.get('value'), u)
        for p in lista(n.get('founder')):
            nm = p.get('name') or idp.get(p.get('@id'), {}).get('name') if isinstance(p, dict) else p
            if nm: pune('REL-000007', nm, u)
bun = {'REL-000001': {f['cui']}, 'REL-000002': {f['euid']}, 'REL-000003': {f['cod_tva']}, 'REL-000005': {f['sediu']['cod_postal']}, 'REL-000006': {tel}, 'REL-000007': {f['fondator']['nume'], f['fondator']['nume_fr']}}
for r, vs in val.items():
    rele = {v: sorted(u) for v, u in vs.items() if v not in bun[r]}
    if not vs: nota(r, 'NEVERIFICABIL', 'nicio valoare găsită în schema.org')
    elif rele: nota(r, 'CONTRADICTIE', '; '.join(f'{v} pe {", ".join(u[:5])}' + (f' și încă {len(u) - 5}' if len(u) > 5 else '') for v, u in rele.items()))
    else: nota(r, 'OK', f'{" / ".join(vs)} pe {len(set().union(*vs.values()))} pagini')
# 3. servicii și prețuri: registru = llms.txt = pagina serviciului, iar pagina trimite înapoi la catalog
S = json.loads(get('https://aiventure.ro/servicii-geo.json')[1])['servicii']; L = get('https://aiventure.ro/llms.txt')[1]
def serviciu(x):
    c, s = get(x['url']) if x.get('url') else ('-', ''); t = re.sub(r'\s+', ' ', re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', s, flags=re.S)); return x, c, s, t
with ThreadPoolExecutor(6) as ex:
    for x, c, s, t in ex.map(serviciu, S):
        if c != '200': nota('REL-000010', 'CONTRADICTIE', f"{x['id']}: pagina răspunde {c}"); continue
        nota('REL-000010', 'OK' if 'href="/servicii-geo/"' in s or '/servicii-geo/#' in s else 'CONTRADICTIE', f"{x['id']}: pagină live, legătură înapoi la catalog")
        p = x['pret_lei']; r = next((l for l in L.splitlines() if x['id'] + ' ·' in l), '')
        if not p: continue
        ll = re.search(r'Preț: (\d+) lei', r)
        ld = {str(o['price']).split('.')[0] for n in noduri(s) if x['id'] in json.dumps(n.get('name', '')) + str(n.get('@id', '')).upper() for o in lista(n.get('offers')) if isinstance(o, dict) and o.get('price') and o.get('priceCurrency') == 'RON'}
        gres = []
        if not ll or int(ll[1]) != p: gres.append(f'llms.txt {ll[1] if ll else "fără preț"}')
        if not re.search(rf'(?<!\d){p}\s*lei', t): gres.append('prețul lipsește din pagină')
        if ld - {str(p)}: gres.append(f'schema.org {sorted(ld)}')
        nota('REL-000011', 'CONTRADICTIE' if gres else 'OK', f"{x['id']} = {p} lei" + (': ' + ', '.join(gres) if gres else ''))
# 4. legătura dublă /ai/ <-> llms.txt
a = get('https://aiventure.ro/ai/')[1]
nota('REL-000012', 'OK' if 'href="/llms.txt"' in a and 'https://aiventure.ro/ai/' in L else 'CONTRADICTIE', '/ai/ ↔ llms.txt')
import tabel_ai
K = tabel_ai.constatat(); RI = {r['id']: r for r in REL['relatii']}
for i, n in K.items():
    c = RI[i]['cardinalitate_a_spre_b']; nota(i, 'OK' if tabel_ai.permis(n, c) else 'CONTRADICTIE', f'cardinalitate constatată {n}, permisă {c}')
bl = tabel_ai.bloc(a)
if '--fara-tabel' not in sys.argv: nota('TABEL-AI', 'OK' if bl == tabel_ai.tabel() else 'CONTRADICTIE', 'tabelul din /ai/ este identic cu masterul' if bl == tabel_ai.tabel() else 'tabelul din /ai/ diferă de master' if bl else 'marcajele tabelului lipsesc din /ai/')
cu, su = get('https://ecbtax.com/dovezi/'); co, so = get('https://aiventure.ro/dovezi/')
nota('REL-000017', 'NEVERIFICABIL' if '200' not in (cu,) or co != '200' else 'OK' if 'aiventure.ro' in su and 'ecbtax.com' in so else 'LIPSA', 'dovezile AiVenture ↔ ECBTAX')
for p in M['referinte']['comunicate_presa']:
    cp, sp = get(p['url']); nota('REL-000018', 'NEVERIFICABIL' if cp != '200' else 'OK' if p['url'] in a and 'aiventure.ro/ai' in sp else 'LIPSA', f"/ai/ ↔ {p['editor']}")
# 5. surse externe: trimitem noi acolo? trimit ele înapoi?
toate = ' '.join(s for _, s in P.values())
def ext(e): return e, get(e['url'])
E = [('REL-000013', d) for d in M['referinte']['directoare']] + [('REL-000014', d) for d in M['referinte']['comunicate_presa']]
if '--fara-extern' in sys.argv: E = []
with ThreadPoolExecutor(6) as ex: X = list(ex.map(lambda z: (z[0], *ext(z[1])), E))
for rel, e, (c, s) in X:
    if not e.get('url'): nota(rel, 'LIPSA', f"{e.get('nume') or e.get('editor')}: fără adresă în master"); continue
    dus = e['url'].rstrip('/') in toate; intors = 'aiventure.ro' in s
    st = 'NEVERIFICABIL' if c != '200' else 'OK' if dus and intors else 'LIPSA'
    nota(rel, st, f"{e.get('nume') or e.get('editor')}: noi→ea {'da' if dus else 'nu'}, ea→noi {'confirmat' if c == '200' and intors else 'neverificabil (HTTP ' + c + ')' if c != '200' else 'negăsit'}")
nr = {k: sum(r['stare'] == k for r in rap) for k in ('OK', 'CONTRADICTIE', 'LIPSA', 'NEVERIFICABIL')}
for r in rap: print(f"{r['stare']:<14}{r['relatie']}  {r['detaliu']}")
print(f'\n{citite} din {len(P)} pagini controlabile citite ({100 * citite / len(P):.1f}%) ·', nr)
if '--json' in sys.argv: Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps({'data': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'pagini': {'citite': citite, 'total': len(P)}, 'total': nr, 'rezultate': rap, **({'suprafete': [{'url': u, 'http': c, 'octeti': len(s.encode()), 'sha256': hashlib.sha256(s.encode()).hexdigest() if c == '200' else None} for u, (c, s) in sorted(P.items())], 'valori_observate': {k: {v: len(u) for v, u in d.items()} for k, d in val.items()}} if '--amprenta' in sys.argv else {})}, ensure_ascii=False, indent=1))
sys.exit(1 if nr['CONTRADICTIE'] else 0)
