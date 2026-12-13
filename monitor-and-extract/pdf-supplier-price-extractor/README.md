# PDF Supplier Price List Extractor

Turn text-based supplier price tables into reviewable SKU, pack and unit costs. Export eligible rows for Supplier Margin Impact.

- [Open in Apify](https://apify.com/dataengine/pdf-supplier-price-extractor)
- [Synthetic demo input](demo.json) and [saved JSON result](output.json)
- [Importable n8n workflow](n8n.json)

## Run the demo


```bash
curl --fail-with-body -X POST \
  'https://api.apify.com/v2/actors/dataengine~pdf-supplier-price-extractor/runs?maxTotalChargeUsd=0.12' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data @demo.json
```

Wait for the returned run ID to reach SUCCEEDED. Read the OUTPUT record from its default key-value store.

## Use your own input

In Apify Console, turn off the demo and upload a ruled, text-based PDF. Inspect review rows before passing supplier-margin.json as supplierRows to Supplier Margin Impact alongside your catalog and previous quote. Use Restricted access for sensitive inputs.

The synthetic demo has no delivery fee. Live pricing is $0.12 per completed extraction with rows.

## Use from n8n

Import n8n.json and select a Header Auth credential containing your Apify Bearer token on each HTTP Request node. The workflow starts in manual demo mode. When scheduling live runs, serialize each source and save checkpoints only after successful downstream delivery. Set a credential in n8n rather than putting a token in exported workflow JSON.
