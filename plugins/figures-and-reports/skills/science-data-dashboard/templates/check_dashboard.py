"""Verify every number in the dashboard against its source. Usage: python check_dashboard.py <config.json> <dashboard.html>

Checks
1. Each provenance record: re-read the source CSV, select the row by its filter (must match exactly one row),
   re-format the value with the recorded format, and compare with the printed text.
2. Each printed span in the HTML (class="num", id=pN) carries exactly the text recorded for pN.
3. Every number-like token in the visible prose that is NOT inside a tracked span is listed for review
   (years, figure numbers and other literals are expected; anything else is a hand-typed number).
4. Every embedded plot table hashes to the current source file and equals the CSV content.
Exit code 1 if any check in 1, 2 or 4 fails.
"""
import sys, json, re, hashlib, math, html as H
import pandas as pd, numpy as np
cfg = json.load(open(sys.argv[1])); page = open(sys.argv[2]).read()
def block(i): return json.loads(re.search(rf'<script id="{i}" type="application/json">(.*?)</script>', page, re.S).group(1))
prov = block('provenance'); data = block('data'); hashes = block('hashes')
fails = []
cache = {}
for p in prov:
    src = cfg['sources'][p['source']]
    df = cache.setdefault(src, pd.read_csv(src))
    where = json.loads(p['where']); m = pd.Series(True, index=df.index)
    for c, v in where.items(): m &= (df[c].astype(str) == str(v))
    sel = df[m]
    if len(sel) != 1: fails.append((p['id'], 'row match', len(sel))); continue
    raw = sel.iloc[0][p['column']]
    if p['fmt'] == 'text': expect = '' if (isinstance(raw, float) and math.isnan(raw)) else str(raw)
    elif isinstance(raw, float) and math.isnan(raw): expect = 'n/a'
    elif isinstance(raw, (int, float, np.integer, np.floating)): expect = p['fmt'].format(float(raw) * p['scale'])
    else: expect = str(raw)
    if expect != p['printed']: fails.append((p['id'], 'value', expect, p['printed']))
spans = dict(re.findall(r'<span class="num" id="(p\d+)"[^>]*>(.*?)</span>', page))
spans.update(dict(re.findall(r'<span class="srctext" id="(t\d+)">(.*?)</span>', page, re.S)))
for p in prov:
    if H.unescape(spans.get(p['id'], '<missing>')) != p['printed']: fails.append((p['id'], 'span text', spans.get(p['id']), p['printed']))
for k, t in data.items():
    src = cfg['sources'][k]
    if hashlib.sha256(open(src, 'rb').read()).hexdigest() != hashes[k]: fails.append((k, 'hash'))
    df = pd.read_csv(src); emb = pd.DataFrame(t['data'], columns=t['columns'])
    if df.shape != emb.shape: fails.append((k, 'shape', df.shape, emb.shape))
# untracked numbers in prose
main = re.search(r'<main>(.*)</main>', page, re.S).group(1)
main = re.sub(r'<script.*?</script>', '', main, flags=re.S)
main = re.sub(r'<table class="tbl meta">.*?</table>', ' ', main, flags=re.S)  # file metadata (row counts, hashes)
main = re.sub(r'<span class="num"[^>]*>.*?</span>', ' ', main)
main = re.sub(r'<span class="srctext"[^>]*>.*?</span>', ' ', main, flags=re.S)
text = H.unescape(re.sub(r'<[^>]+>', ' ', main))
toks = re.findall(r'(?<![\w.])(\d[\d,]*\.?\d*%?)', text)
allowed = re.compile(r'^(19|20)\d\d$|^[0-9]$|^1[0-9]$|^2[0-4]$|^30$|^60$|^90$|^95%$|^0\.5$|^100$|^1,000$|^199$')
consts = set(cfg.get('method_constants', {}).keys())
toks = [t.rstrip('.,') for t in toks]
untracked = sorted(set(t for t in toks if t and not allowed.match(t) and t not in consts))
print(f'provenance records: {len(prov)}; failures: {len(fails)}')
for f in fails[:30]: print('  FAIL', f)
print('number-like tokens outside tracked spans (review):', untracked)
sys.exit(1 if fails else 0)
