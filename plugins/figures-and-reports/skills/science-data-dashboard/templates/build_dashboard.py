"""Build the self-contained Kays yard/woods dashboard (one offline HTML file).

Usage: python build_dashboard.py <config.json> <out.html>

Number provenance: every number printed in prose or tables is produced by Prov.num(), which looks the
value up in a named source CSV by row filter and column, formats it, and records
(source, filter, column, raw value, printed text) in a provenance list. The list is embedded in the HTML
(id="provenance") and written to <out>_provenance.csv; check_dashboard.py re-reads every source CSV and
confirms each printed number. Plots draw only from tables embedded verbatim from the source CSVs
(with their sha256), so a figure cannot show a number the source does not contain.
"""
import sys, os, json, hashlib, html, math
import numpy as np, pandas as pd

CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SRC = CFG['sources']            # name -> csv path
TABLES = {}                     # name -> DataFrame
HASH = {}
for k, p in SRC.items():
    if os.path.exists(p):
        TABLES[k] = pd.read_csv(p)
        HASH[k] = hashlib.sha256(open(p, 'rb').read()).hexdigest()

class Prov:
    def __init__(self): self.rows = []
    def num(self, src, where, col, fmt='{:.2f}', scale=1.0, suffix=''):
        df = TABLES[src]; m = pd.Series(True, index=df.index)
        for c, v in where.items(): m &= (df[c].astype(str) == str(v))
        sel = df[m]
        if len(sel) != 1:
            raise ValueError(f'provenance lookup {src} {where} {col} matched {len(sel)} rows')
        raw = sel.iloc[0][col]
        if raw is None or (isinstance(raw, float) and math.isnan(raw)):
            txt = 'n/a'
        else:
            txt = fmt.format(float(raw) * scale) if isinstance(raw, (int, float, np.integer, np.floating)) else str(raw)
        pid = f'p{len(self.rows)}'
        self.rows.append(dict(id=pid, source=src, where=json.dumps(where), column=col, raw=None if txt == 'n/a' else float(raw) if isinstance(raw, (int, float, np.integer, np.floating)) else str(raw),
                              fmt=fmt, scale=scale, printed=txt))
        return f'<span class="num" id="{pid}" title="{html.escape(src)}: {html.escape(col)}">{txt}{suffix}</span>'
    def txt(self, src, where, col):
        df = TABLES[src]; m = pd.Series(True, index=df.index)
        for c, v in where.items(): m &= (df[c].astype(str) == str(v))
        sel = df[m]
        if len(sel) != 1: raise ValueError(f'text lookup {src} {where} {col} matched {len(sel)} rows')
        raw = sel.iloc[0][col]; txt = '' if (isinstance(raw, float) and math.isnan(raw)) else str(raw)
        pid = f't{len(self.rows)}'
        self.rows.append(dict(id=pid, source=src, where=json.dumps(where), column=col, raw=txt, fmt='text', scale=1.0, printed=txt))
        return f'<span class="srctext" id="{pid}">{html.escape(txt)}</span>'
P = Prov()

def esc(s): return html.escape(str(s))
def table_html(df, cols, labels=None, src=None, key_cols=None, fmts=None, max_rows=None, cls='tbl'):
    """Render a table; numeric cells go through Prov.num when src and key_cols are given."""
    labels = labels or cols; fmts = fmts or {}
    out = [f'<table class="{cls}"><thead><tr>' + ''.join(f'<th>{esc(l)}</th>' for l in labels) + '</tr></thead><tbody>']
    rows = df if max_rows is None else df.head(max_rows)
    for _, r in rows.iterrows():
        tds = []
        for c in cols:
            v = r[c]
            if src and key_cols and c in fmts and not (isinstance(v, float) and math.isnan(v)):
                tds.append('<td class="r">' + P.num(src, {k: r[k] for k in key_cols}, c, fmts[c]) + '</td>')
            elif isinstance(v, float) and math.isnan(v):
                tds.append('<td class="r">&ndash;</td>')
            elif src and key_cols:
                tds.append('<td>' + P.txt(src, {k: r[k] for k in key_cols}, c) + '</td>')
            else:
                tds.append(f'<td>{esc(v)}</td>')
        out.append('<tr>' + ''.join(tds) + '</tr>')
    out.append('</tbody></table>')
    return ''.join(out)

SECTIONS = []   # (id, title, html)
RESERVED = {'data', 'hashes', 'provenance', 'plotlyjs'}
def section(sid, title, body):
    assert sid not in RESERVED, f'section id {sid} collides with a reserved element id'
    SECTIONS.append((sid, title, body))

# section builders are registered by modules listed in the config
for mod in CFG.get('section_modules', []):
    exec(open(mod).read())

# ---------------- assemble ----------------
if CFG.get('section_order'):
    o = {s: i for i, s in enumerate(CFG['section_order'])}
    SECTIONS.sort(key=lambda x: o.get(x[0], 999))
embed = {k: json.loads(TABLES[k].to_json(orient='split')) for k in CFG.get('embed', []) if k in TABLES}
plotly_js = open(CFG['plotly_js']).read()
nav = ''.join(f'<a href="#{sid}">{esc(t)}</a>' for sid, t, _ in SECTIONS)
body = ''.join(f'<section id="{sid}"><h2>{esc(t)}</h2>{h}</section>' for sid, t, h in SECTIONS)
prov_df = pd.DataFrame(P.rows)
prov_df.to_csv(OUT.replace('.html', '_provenance.csv'), index=False)
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>{esc(CFG['title'])}</title>
<style>{open(CFG['css']).read()}</style>
<script id="plotlyjs">{plotly_js}</script>
</head><body>
<header><h1>{esc(CFG['title'])}</h1><p class="sub">{CFG['subtitle']}</p><nav>{nav}</nav></header>
<main>{body}</main>
<script id="data" type="application/json">{json.dumps(embed)}</script>
<script id="hashes" type="application/json">{json.dumps({k: HASH[k] for k in embed})}</script>
<script id="provenance" type="application/json">{prov_df.to_json(orient='records')}</script>
<script>{open(CFG['js']).read()}</script>
</body></html>"""
open(OUT, 'w').write(page)
print('wrote', OUT, round(os.path.getsize(OUT) / 1e6, 2), 'MB;', len(P.rows), 'tracked numbers;', len(SECTIONS), 'sections')
