# RAG Knowledge Base Auto Sync

Send Markdown upserts and confirmed deletes to your RAG pipeline. Export document versions for release verification.

- [Open in Apify](https://apify.com/dataengine/rag-knowledge-base-sync)
- [Synthetic demo input](demo.json) and [saved JSON result](output.json)
- [Importable n8n workflow](n8n.json)

## Run the demo

```bash
curl --fail-with-body -X POST \
  'https://api.apify.com/v2/actors/dataengine~rag-knowledge-base-sync/runs?maxTotalChargeUsd=0.20' \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data @demo.json
```

Wait for the returned run ID to reach SUCCEEDED. Read the OUTPUT record from its default key-value store.

## Use your own input

Turn off the demo and provide an authorized public website or sitemap. Apply operations.json by chunkId, archive the matching document manifest with your retrieval release and persist OUTPUT.state after the destination acknowledges the batch.

The synthetic demo has no delivery fee. Live pricing is $0.20 per successful check.

## Use from n8n

Import n8n.json and select a Header Auth credential containing your Apify Bearer token on each HTTP Request node. The workflow starts in manual demo mode. When scheduling live runs, serialize each source and save checkpoints only after successful downstream delivery. Set a credential in n8n rather than putting a token in exported workflow JSON.

[Walk through partial success, replay and checkpoint updates](checkpoint-replay.md) before enabling the workflow schedule.
