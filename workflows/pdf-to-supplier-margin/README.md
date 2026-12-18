# PDF supplier price list → Supplier Margin Impact (synthetic walkthrough)

> **Synthetic demo data.** The supplier, products, prices and sales volumes are fictional. Files marked
> *expected* were derived from the Actors' source code: the table was checked with the extractor's PDF library
> (pdfplumber 0.11.11) and the margins with the documented formulas. No Actor was run to produce them.

A supplier sends a new PDF price list. You want to know which SKUs lose margin and what the new quote does to gross profit.
The same SKUs (`000101`–`000104`) flow through every step.

| Step | File | What it is |
|---|---|---|
| 0 | [synthetic-supplier-price-list.pdf](synthetic-supplier-price-list.pdf) | Ruled, text-based price table: SKU, Description, Pack price, Pack qty, Currency |
| 1 | [1-pdf-extractor-input.json](1-pdf-extractor-input.json) | Input for [PDF Supplier Price List Extractor](https://apify.com/dataengine/pdf-supplier-price-extractor). The PDF is embedded as `pdfBase64`, so no upload or URL is needed |
| 2 | [2-expected-pdf-output.json](2-expected-pdf-output.json) | *Expected* `OUTPUT`: 3 accepted rows and 1 review row. `1,250` is ambiguous with `numberFormat: auto` |
| 3 | [3-supplier-margin.json](3-supplier-margin.json) | *Expected* `supplier-margin.json`: accepted rows only (`sku`, `currency`, `pack_cost`, `pack_units`) |
| 4 | [4-supplier-margin-impact-input.json](4-supplier-margin-impact-input.json) | Input for [Supplier Margin Impact](https://apify.com/dataengine/supplier-margin-impact): your catalog, step 3 as `supplierRows` and last quarter's quote as `previousSupplierRows` |
| 5 | [5-expected-supplier-margin-output.json](5-expected-supplier-margin-output.json) | *Expected* `REPORT.json` |

## What the report shows

| SKU | Unit cost (old → new) | Margin (old → new) | Gross profit change / 30 days | Note |
|---|---|---|---|---|
| 000103 Gasket set | 2.50 → 3.30 EUR | 54.5 % → 40.0 % | −96.00 EUR | Cost increase |
| 000101 Filter cartridge | 1.90 → 2.10 EUR | 32.1 % → 25.0 % | −60.00 EUR | Below the 30 % floor: recommended net price 3.00 EUR |
| 000102 Valve seal kit | 19.80 → 19.80 EUR | 31.7 % | 0.00 | Unchanged |
| 000104 O-ring assortment | — | — | — | `no_supplier_match` / `removed` |

The total impact is −156.00 EUR at the prior volume.

**Resolve review rows before running the margin check.** SKU 000104 is still in the supplier's PDF. Its price `1,250` is
ambiguous: it could be 1.250 or 1250. The extractor keeps that row out of `supplier-margin.json`, so Supplier Margin Impact
reports it as removed. Confirm the value with the supplier, or rerun the extraction with `numberFormat: "dot"` or
`"comma"` if you know the convention. Only then treat a removal as real.

Keep SKUs as JSON strings so leading zeros survive (`"000101"`, not `101`).

## Check it offline

```bash
pip install jsonschema
python workflows/pdf-to-supplier-margin/verify.py
```

The checker makes no network calls and runs no Actor. It checks four things:

- every example input in this repository validates against the Actor schemas in [`schemas/`](../../schemas);
- the files above are consistent with each other;
- the expected report matches an independent calculation of the documented formulas;
- that calculation reproduces the published [Supplier Margin Impact example](../../audits/supplier-margin-impact).

## Run it for real

Running both Actors is billed: $0.12 per completed extraction with rows, then $2.00 per completed audit. Set
`maxTotalChargeUsd` on each run. Then:

1. Run the extractor with step 1.
2. Review `OUTPUT`.
3. Pass the run's own `supplier-margin.json` as `supplierRows`.
