# Shared helpers for section modules (executed inside build_dashboard.py).
def fmt_for(units):
    u = str(units).lower()
    if 'proportion' in u or 'overlap' in u: return '{:.2f}'
    if 'hour' in u: return '{:.2f}'
    if 'percent' in u or '%' in u: return '{:.1f}'
    if 'ratio' in u: return '{:.2f}'
    return '{:.3g}'

def rtable(src, tests, key_cols=('species', 'test', 'contrast'), extra_where=None, show_method=False, species_order=None, label_map=None, hide_missing=True, max_rows=None):
    """Long-schema results rows -> HTML table with every number tracked."""
    df = TABLES[src]
    d = df[df.test.isin(tests)].copy()
    if extra_where:
        for c, v in extra_where.items(): d = d[d[c].astype(str) == str(v)]
    if hide_missing: d = d[d.estimate.notna()]
    if species_order: d['__o'] = d.species.map({s: i for i, s in enumerate(species_order)}).fillna(999); d = d.sort_values(['__o', 'test', 'contrast'])
    rows = []
    for _, r in (d if max_rows is None else d.head(max_rows)).iterrows():
        key = {c: r[c] for c in key_cols if c in d.columns and not (isinstance(r[c], float) and math.isnan(r[c]))}
        f = fmt_for(r.units)
        est = P.num(src, key, 'estimate', f)
        ci = (P.num(src, key, 'ci_low', f) + ' to ' + P.num(src, key, 'ci_high', f)) if not pd.isna(r.ci_low) else '&ndash;'
        pv = P.num(src, key, 'p_value', '{:.3f}') if not pd.isna(r.p_value) else '&ndash;'
        ne = P.num(src, key, 'n_events', '{:,.0f}') if not pd.isna(r.n_events) else '&ndash;'
        tl = (label_map or {}).get(r.test, r.test)
        cells = [esc(r.species), esc(tl), P.txt(src, key, 'contrast'), est, ci, pv, ne, P.txt(src, key, 'units')]
        if show_method: cells += [P.txt(src, key, 'interpretation')]
        rows.append('<tr>' + ''.join(f'<td class="r">{c}</td>' if i in (3, 4, 5, 6) else f'<td>{c}</td>' for i, c in enumerate(cells)) + '</tr>')
    hdr = ['species', 'test', 'contrast', 'estimate', '95% CI', 'p', 'n events', 'units'] + (['what it means'] if show_method else [])
    return ('<div class="scroll"><table class="tbl"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in hdr) + '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')

def V(src, where, col='estimate', fmt='{:.2f}', **k):
    return P.num(src, where, col, fmt, **k)
