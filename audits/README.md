# DataEngine commercial audits

| Product | Use | Price for a completed eligible audit |
| --- | --- | --- |
| Supplier Margin Impact | Compare old and new supplier quotes, normalize pack costs and rank projected SKU profit losses | $2.00 |
| RAG Release Verification | Compare ranked retrieval hits to judged expected documents and catch stale versions before release | $1.50 |
| Demand vs Sell-through Monitor | Flag categories where search interest rises faster than unit sales | $2.00 |

[Supplier Margin Impact in Apify Store](https://apify.com/dataengine/supplier-margin-impact). The other two Actors are staged for release. Their example files and saved reports are available below.

## Synthetic reports

The built-in demo uses an empty JSON object and has no event charge. The static reports use fictional inputs. Running the full sample input follows the paid audit path.

| Product | Full input | Static reports |
| --- | --- | --- |
| Supplier Margin Impact | [JSON](supplier-margin-impact/input.json) | [JSON](supplier-margin-impact/output.json) · [CSV](supplier-margin-impact/output.csv) |
| RAG Release Verification | [JSON](rag-release-verification/input.json) | [JSON](rag-release-verification/output.json) · [CSV](rag-release-verification/output.csv) |
| Demand vs Sell-through Monitor | [JSON](demand-sell-through-monitor/input.json) | [JSON](demand-sell-through-monitor/output.json) · [CSV](demand-sell-through-monitor/output.csv) |

## API

Set `APIFY_TOKEN` to a scoped token that can run the Actor and read its run storage. Use the identifier and event budget for your audit from the following table.

| Actor API identifier | Maximum event charge in USD |
| --- | --- |
| `dataengine~supplier-margin-impact` | 2.00 |
| `dataengine~rag-release-verification` | 1.50 |
| `dataengine~demand-sell-through-monitor` | 2.00 |

```bash
actor=dataengine~supplier-margin-impact
budget=2.00
curl --fail-with-body -sS \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H 'Content-Type: application/json' \
  --data-binary '{}' \
  "https://api.apify.com/v2/acts/$actor/runs?maxTotalChargeUsd=$budget"
```

The example starts the free demo. For a paid audit, use `--data-binary @your-input.json`. Save `data.id` and poll `GET /v2/actor-runs/{id}` with the same token. After `SUCCEEDED`, use `data.defaultKeyValueStoreId` to fetch `GET /v2/key-value-stores/{id}/records/OUTPUT`. Retrieve `REPORT.json` or `REPORT.csv` from that same store. If the start request's response is lost, look up the existing run before resubmitting.

## Automation

In n8n, store the bearer token in a Header Auth credential and use an HTTP Request node to POST the input. Keep automatic retries disabled on the start node. Save the run ID, wait and poll for up to three minutes, and route terminal failure or a polling timeout to a written alert. On success, fetch the manifest and required report.

- **Supplier Margin Impact.** Trigger when an approved supplier quote arrives. Route the highest projected losses in each currency to pricing.
- **RAG Release Verification.** Trigger from CI after exporting retrieval hits. Use the report summary's verdict to decide whether to block deployment. A successful Apify run indicates report delivery.
- **Demand vs Sell-through Monitor.** Schedule after both exports arrive each week. Route ranked priority categories to merchandising and incompatible series to data review.

## Limitations

- **Supplier Margin Impact.** Each source supports up to 10,000 rows and 4 MB. Quote matching is case sensitive after trimming. Preserve leading zeros with string SKUs. Use aligned old and new quotes. Currency buckets stay separate. Projections hold volume and net retail price constant.
- **RAG Release Verification.** Supply judged queries and ordered hits for the same query IDs. Supports up to 1,000 queries and 100 hits or references per query. Evaluating answer grounding or factual accuracy requires a separate evaluation.
- **Demand vs Sell-through Monitor.** Use compatible Google Trends and sales exports with aligned weekly or monthly periods. Each CSV supports up to 20,000 rows and 4 MB. Search interest is relative, and the report does not establish causation.

## Confidential inputs

In the account that owns the runs, set **General resource access → Restricted** in **Apify Console → Settings → Login & Privacy** (or **Security & Privacy** in an organization) before submitting confidential data. Keep **Share run data with developers** off for sensitive runs. Including a run link in an Actor issue shares its input and output with the developer. Use synthetic reproductions for support and keep report links out of public channels.

[Apify resource access](https://docs.apify.com/account/collaboration/general-resource-access) · [Apify API](https://docs.apify.com/api/v2/actors-runs-post) · [n8n HTTP Request node](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)
