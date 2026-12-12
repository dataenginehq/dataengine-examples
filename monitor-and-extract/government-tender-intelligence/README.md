# Government Tender Intelligence

Find relevant procurement opportunities from the official EU TED Search API. Track new tenders and amendments by country, CPV, budget and deadline.

- [Open in Apify](https://apify.com/dataengine/government-tender-intelligence)
- [Synthetic demo input](demo.json) and [saved JSON result](output.json)
- [Importable n8n workflow](n8n.json)

## Run the demo

```bash
curl --fail-with-body -X POST \
  'https://api.apify.com/v2/actors/dataengine~government-tender-intelligence/runs?maxTotalChargeUsd=0.12' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data @demo.json
```

Wait for the returned run ID to reach SUCCEEDED. Read the OUTPUT record from its default key-value store.

## Use your own input

Use [live-input.json](live-input.json) for a Germany and France software tender search. Save the last acknowledged checkpoint and pass it as state for incremental alerts.

The synthetic demo has no delivery fee. Live pricing is $0.12 per completed search.

## Use from n8n

Import n8n.json and select a Header Auth credential containing your Apify Bearer token on each HTTP Request node. The workflow starts in manual demo mode. When scheduling live runs, serialize each source and save checkpoints only after successful downstream delivery. Set a credential in n8n rather than putting a token in exported workflow JSON.
