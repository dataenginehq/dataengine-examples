"""Offline check for the DataEngine examples. Runs no Actor and makes no network calls.

    pip install jsonschema
    python workflows/pdf-to-supplier-margin/verify.py

1. Every example input in this repository validates against the Actor input schema in schemas/ and, where the
   Actor applies a stricter validation schema (schemas/<actor>/validation_schema.json), against that one too.
2. The PDF -> Supplier Margin Impact walkthrough is internally consistent: the same SKUs flow through,
   supplier-margin.json contains exactly the accepted extractor rows, and the expected margin report matches
   an independent calculation with the documented formulas.
3. That calculator reproduces the published Supplier Margin Impact example (audits/) exactly.
"""
import base64, csv, io, json, pathlib, sys
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_CEILING, localcontext

import jsonschema

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
SCHEMA_KEYS = ('type', 'properties', 'required', 'additionalProperties')
DROP = ('editor', 'sectionCaption', 'sectionDescription', 'prefill', 'title', 'description', 'isSecret', 'nullable',
        'resourceType', 'example')
INPUTS = {  # example input file -> Actor slug
    'monitor-and-extract/b2b-hiring-intent-finder/input.json': 'b2b-hiring-intent-finder',
    'monitor-and-extract/government-tender-intelligence/demo.json': 'government-tender-intelligence',
    'monitor-and-extract/government-tender-intelligence/live-input.json': 'government-tender-intelligence',
    'monitor-and-extract/competitor-price-profit-monitor/input.json': 'competitor-price-profit-monitor',
    'monitor-and-extract/competitor-price-profit-monitor/import-example.json': 'competitor-price-profit-monitor',
    'monitor-and-extract/pdf-supplier-price-extractor/demo.json': 'pdf-supplier-price-extractor',
    'monitor-and-extract/app-review-release-intelligence/input.json': 'app-review-release-intelligence',
    'monitor-and-extract/app-review-release-intelligence/import-example.json': 'app-review-release-intelligence',
    'monitor-and-extract/rag-knowledge-base-sync/demo.json': 'rag-knowledge-base-sync',
    'audits/supplier-margin-impact/input.json': 'supplier-margin-impact',
    'audits/rag-release-verification/input.json': 'rag-release-verification',
    'audits/demand-sell-through-monitor/input.json': 'demand-sell-through-monitor',
    'n8n/order-workflow-input.json': 'ai-crash-simulator',
    'monitor-and-extract/b2b-hiring-intent-finder/live-input.json': 'b2b-hiring-intent-finder',
    'monitor-and-extract/pdf-supplier-price-extractor/input.json': 'pdf-supplier-price-extractor',
    'monitor-and-extract/government-tender-intelligence/input.json': 'government-tender-intelligence',
    'monitor-and-extract/rag-knowledge-base-sync/input.json': 'rag-knowledge-base-sync',
    'workflows/pdf-to-supplier-margin/1-pdf-extractor-input.json': 'pdf-supplier-price-extractor',
    'workflows/pdf-to-supplier-margin/4-supplier-margin-impact-input.json': 'supplier-margin-impact',
}


def load(path):
    return json.loads((ROOT / path).read_text('utf-8-sig'))


def validator(slug, name='input_schema'):
    schema = load(f'schemas/{slug}/{name}.json')
    s = {k: json.loads(json.dumps(schema[k])) for k in SCHEMA_KEYS if k in schema}
    s.setdefault('additionalProperties', False)
    for prop in s['properties'].values():
        for key in DROP:
            prop.pop(key, None)
    return jsonschema.Draft7Validator(s)


def landed(q):
    return D(str(q['pack_cost'])) / int(q['pack_units']) + D(str(q.get('extra_unit_cost') or '0'))


def fmt(value, places):
    return f'{value:.{places}f}'


def margin_report(inp):
    """Independent re-implementation of the formulas documented in the Supplier Margin Impact README."""
    floor, step = inp.get('marginFloorPercent', 20), D(str(inp.get('priceIncrement', '0.01')))

    def group(rows):
        g = defaultdict(list)
        for r in rows:
            g[str(r['sku'])].append(r)
        return g

    cat, sup = group(inp['catalogRows']), group(inp['supplierRows'])
    prev = group(inp['previousSupplierRows']) if 'previousSupplierRows' in inp else None
    out = []
    with localcontext() as ctx:
        ctx.prec = 44
        for sku, rows in cat.items():
            row = rows[0]
            ssku = row.get('supplier_sku') or sku
            q, oq = sup.get(ssku, []), (prev or {}).get(ssku, [])
            change = ''
            if prev is not None:
                change = ('ambiguous' if len(q) > 1 or len(oq) > 1 else 'added' if q and not oq else
                          'removed' if oq and not q else 'present_in_both' if q and oq else '')
            res = {'sku': sku, 'supplier_sku': ssku, 'currency': row['currency'], 'supplier_change': change}
            status = ('duplicate_catalog_sku' if len(rows) > 1 else 'duplicate_supplier_sku' if len(q) > 1 else
                      'duplicate_previous_supplier_sku' if len(oq) > 1 else 'no_supplier_match' if not q else
                      'no_previous_supplier_match' if prev is not None and not oq else 'matched')
            if status != 'matched' or q[0]['currency'] != row['currency'] or (oq and oq[0]['currency'] != row['currency']):
                out.append((dict(res, status=status if status != 'matched' else 'currency_mismatch'), None))
                continue
            sell = D(str(row['net_sell_price']))
            old = landed(oq[0]) if oq else D(str(row['current_unit_cost']))
            new, units = landed(q[0]), int(row['units_sold'])
            om, nm = (sell - old) / sell * 100, (sell - new) / sell * 100
            rec = None
            if floor < 100:
                rec = (max(sell, new / (1 - D(floor) / 100)) / step).to_integral_value(rounding=ROUND_CEILING) * step
            delta = (old - new) * units
            flags = [n for n, c in (('cost_increased', new > old), ('below_margin_floor', nm < floor),
                                    ('below_cost', new > sell), ('cost_decreased', new < old)) if c]
            res.update(status='matched', flags=','.join(flags), units_sold=units, net_sell_price=fmt(sell, 6),
                       current_unit_cost=fmt(old, 6), new_unit_cost=fmt(new, 6), old_margin_percent=fmt(om, 4),
                       new_margin_percent=fmt(nm, 4), gross_profit_delta=fmt(delta, 6),
                       loss_at_prior_volume=fmt(max(-delta, D(0)), 6), unit_cost_delta=fmt(new - old, 6),
                       old_gross_profit=fmt((sell - old) * units, 6), new_gross_profit=fmt((sell - new) * units, 6),
                       recommended_net_price=fmt(rec, 6) if rec is not None else None)
            out.append((res, delta))
        if prev is not None:
            linked = {r.get('supplier_sku') or s for s, rs in cat.items() for r in rs}
            for s in sorted(set(prev).symmetric_difference(sup) - linked):
                qs = sup.get(s) or prev[s]
                out.append(({'sku': '', 'supplier_sku': s, 'currency': qs[0]['currency'], 'status': 'outside_catalog',
                             'supplier_change': 'ambiguous' if len(qs) != 1 else 'added' if s in sup else 'removed'}, None))
        out.sort(key=lambda p: (p[1] is None, p[0]['currency'], p[1] if p[1] is not None else 0, p[0]['sku']))
        totals = defaultdict(lambda: {'net': D(0), 'loss': D(0), 'gain': D(0)})
        for r, d in out:
            if d is not None:
                t = totals[r['currency']]
                t['net'] += d; t['loss'] += max(-d, D(0)); t['gain'] += max(d, D(0))
        summary = {'demo': False, 'sales_period_days': inp.get('salesPeriodDays', 30), 'margin_floor_percent': floor,
                   'catalog_unique_skus': len(cat), 'supplier_unique_skus': len(sup),
                   'supplier_sku_presence_checked': prev is not None,
                   'supplier_change_counts': dict(sorted(Counter(r['supplier_change'] for r, _ in out if r['supplier_change']).items())),
                   'status_counts': dict(sorted(Counter(r['status'] for r, _ in out).items())),
                   'gross_profit_impact_by_currency': {c: {k: fmt(v, 6) for k, v in a.items()} for c, a in sorted(totals.items())}}
    return {'summary': summary, 'rows': [r for r, _ in out]}


def main():
    failures = []

    def check(ok, label):
        print(('PASS ' if ok else 'FAIL ') + label)
        if not ok:
            failures.append(label)

    for path, slug in INPUTS.items():
        names = ['input_schema'] + (['validation_schema'] if (ROOT / f'schemas/{slug}/validation_schema.json').exists() else [])
        for name in names:
            errors = [f'{"/".join(map(str, e.path)) or "(root)"}: {e.message[:120]}'
                      for e in validator(slug, name).iter_errors(load(path))]
            check(not errors, f'{path} matches {slug} {name.replace("_", " ")}' + (f' -> {errors}' if errors else ''))

    # published SMA example reproduced by the independent calculator
    pub_in, pub_out = load('audits/supplier-margin-impact/input.json'), load('audits/supplier-margin-impact/output.json')
    rows = lambda text: list(csv.DictReader(io.StringIO(text)))
    mine = margin_report({'catalogRows': rows(pub_in['catalogCsv']), 'supplierRows': rows(pub_in['supplierCsv']),
                          'previousSupplierRows': rows(pub_in['previousSupplierCsv'])})
    strip = lambda rs: [{k: v for k, v in r.items() if v not in ('', None)} for r in rs]
    check(strip(mine['rows']) == strip(pub_out['rows']) and mine['summary'] == pub_out['summary'],
          'calculator reproduces audits/supplier-margin-impact/output.json')

    # walkthrough consistency
    pdf_in = json.loads((HERE / '1-pdf-extractor-input.json').read_text('utf-8'))
    check(base64.b64decode(pdf_in['pdfBase64']) == (HERE / 'synthetic-supplier-price-list.pdf').read_bytes(),
          'pdfBase64 is exactly synthetic-supplier-price-list.pdf')
    ext = json.loads((HERE / '2-expected-pdf-output.json').read_text('utf-8'))
    accepted = [{k: r[k] for k in ('sku', 'currency', 'pack_cost', 'pack_units')} for r in ext['rows'] if r['status'] == 'accepted']
    handoff = json.loads((HERE / '3-supplier-margin.json').read_text('utf-8'))
    check(handoff == accepted, '3-supplier-margin.json == accepted rows of 2-expected-pdf-output.json')
    sma_in = json.loads((HERE / '4-supplier-margin-impact-input.json').read_text('utf-8'))
    check(sma_in['supplierRows'] == handoff, 'Supplier Margin Impact supplierRows == 3-supplier-margin.json')
    skus_pdf = {r['sku'] for r in ext['rows']}
    check(skus_pdf == {r['sku'] for r in sma_in['catalogRows']} == {r['sku'] for r in sma_in['previousSupplierRows']},
          'same SKUs in the PDF, the catalog and the previous quote')
    check(all(isinstance(r['sku'], str) for r in sma_in['catalogRows'] + handoff), 'SKUs are strings (leading zeros kept)')
    expected = json.loads((HERE / '5-expected-supplier-margin-output.json').read_text('utf-8'))
    expected.pop('_note', None)
    check(margin_report(sma_in) == expected, '5-expected-supplier-margin-output.json matches the calculation')
    print(f'\n{len(failures)} failure(s)')
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
