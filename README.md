# DataEngine examples

The CRM article is for reference only while its Actor is under maintenance. Do not start paid runs for that example.

## Choose a worked example before spending credits

| Question | Read on DEV | Check the result |
| --- | --- | --- |
| Did a smaller pack hide a cost increase? | [Compare two PDF price lists](https://dev.to/dataenginehq/turn-two-supplier-pdf-price-lists-into-actionable-margin-decisions-for-224-46dh) | [Inspect the extracted rows](monitor-and-extract/pdf-supplier-price-extractor/). Verify pack size and currency before matching SKUs. |
| Which SKU should I renegotiate first? | [Rank the margin impact](https://dev.to/dataenginehq/your-supplier-raised-prices-which-skus-actually-lose-money-1i1d) | [Compare the saved audit reports](audits/). Multiply the change in unit cost by units sold at fixed volume. |
| Can I safely replay a failed sync? | [Recover from HTTP 503 in n8n](https://dev.to/dataenginehq/save-the-checkpoint-after-the-write-in-an-n8n-document-sync-4f28) | Fail the second write. Check that the cursor stays put and replay produces one copy of the first document. |
| How should a workflow handle invalid CRM rows? | [Follow the n8n branch example](https://dev.to/dataenginehq/a-quality-gate-between-your-scraper-and-your-crm-with-an-n8n-branch-17h3) | Check which records reach the CRM before connecting a live destination. |

Use the saved files for a local review. If the sample fits, open the [DataEngine Actor catalog](https://apify.com/dataengine) and check the input requirements and current fees before starting a run.

[Find a workflow for your use case](https://dataenginehq.github.io/resources/dataengine-workflows.html) and see the corresponding synthetic example, Store link and partner contact.

Ready-to-run inputs for DataEngine's Apify Actors. Copy a JSON file into the Actor's input (JSON tab in Apify Console) or send it as the request body to the Apify API.

This repository contains documentation and example inputs only. It does not contain the Actors' source code.

## Commercial audits

[Supplier Margin Impact, RAG Release Verification, and Demand vs Sell-through Monitor](audits/) include synthetic reports, free demos, API and n8n examples, and instructions for confidential inputs.

[Four checks before changing automation, retrieval or pricing](https://dataenginehq.github.io/resources/four-checks-before-a-change.html) shows how to interpret each saved example and what to review before acting on the result.

## Monitor changes and prepare inputs

- [Government Tender Intelligence](monitor-and-extract/government-tender-intelligence/) — synthetic demo, saved output and importable n8n workflow.
- [PDF Supplier Price List Extractor](monitor-and-extract/pdf-supplier-price-extractor/) — synthetic sample, saved output and importable n8n workflow.
- [RAG Knowledge Base Auto Sync](monitor-and-extract/rag-knowledge-base-sync/) — synthetic demo, saved output and importable n8n workflow.
- [App Review & Release Intelligence](monitor-and-extract/app-review-release-intelligence/) — synthetic demo and importable n8n workflow.
- [Competitor Price & Profit Monitor](monitor-and-extract/competitor-price-profit-monitor/) — synthetic demo and importable n8n workflow.
- [B2B Hiring Intent Finder](monitor-and-extract/b2b-hiring-intent-finder/) — synthetic demo, live input template with the exact company fields and focus categories, and importable n8n workflow.

## End to end: supplier PDF to margin impact

[PDF price list → Supplier Margin Impact](workflows/pdf-to-supplier-margin/) follows one synthetic supplier PDF through extraction, review and margin analysis with the same SKUs, and includes an offline checker (`verify.py`) that needs no Apify account.

## Input reference

[schemas/](schemas/) holds the input and output schema of each Actor, as published in its current build. For B2B Hiring Intent Finder, Competitor Price & Profit Monitor and App Review & Release Intelligence, `validation_schema.json` also lists the exact fields accepted inside each array item.

## Dataset Quality Gate

> **Temporarily under maintenance.** A fix for a rare double-charge issue after a platform restart is being tested. Please don't start new paid runs until this notice is removed. The AI Crash Simulator examples below are not affected.

Deduplicate, normalize and validate scraped data. You get clean rows, rejected rows with reasons, and a 0–100 quality score with a PASS/FAIL gate.

| File | What it shows | Result (Dec 2026) | Run it |
| --- | --- | --- | --- |
| `datasets/lead-list-input.json` | Lead list: duplicate company by website (tracking parameters ignored), required e-mail, US phone validation | 5 rows → 3 clean, score 81.8, gate PASS | [Open example](https://apify.com/dataengine/dataset-quality-gate/examples/deduplicate-and-validate-a-lead-list) |
| `datasets/ecommerce-input.json` | Product feed: duplicate SKU, required title/price/URL, price ≥ 0, rating 0–5, JSON Schema for currency | 7 rows → 3 clean, gate PASS | [Open example](https://apify.com/dataengine/dataset-quality-gate/examples/validate-an-e-commerce-product-dataset) |

Actor page: https://apify.com/dataengine/dataset-quality-gate

## AI Crash Simulator

Static analysis and deterministic fault simulation for exported n8n workflows. Nothing from the workflow is executed: no HTTP requests, no AI calls, no Code nodes.

| File | What it shows | Result (Dec 2026) | Run it |
| --- | --- | --- | --- |
| `n8n/order-workflow-input.json` | 6-node order flow: webhook, two identical POSTs with retryOnFail, AI Agent, IF that loops back; 4 failure scenarios and a $0.35 budget | risk critical; duplicate-write, retry-write, loop and missing-error-branch findings; budget exceeded in 2 scenarios; Basic tier | [Open example](https://apify.com/dataengine/ai-crash-simulator/examples/find-retry-loops-and-duplicate-writes-in-n8n) |

Actor page: https://apify.com/dataengine/ai-crash-simulator

The simulator models selected n8n behavior; it is not an n8n runtime. Expressions, Code nodes and real provider responses are not evaluated, so a clean report is not proof that a workflow is safe.

## Guide: testing n8n workflows for failure

The order workflow above is the example used in [Testing an n8n workflow for HTTP 503, timeouts, retries and repeated webhooks](https://dataenginehq.github.io/resources/testing-n8n-workflows-for-failure.html). The guide explains each failure and its fix and includes a small mock API for reproducing them locally; it works without any DataEngine tool.

## Use from n8n

*(Dataset Quality Gate is temporarily under maintenance; see above.)*

1. Apify node → **Run an Actor and get dataset**, Actor `dataengine/dataset-quality-gate`, your scraper's dataset ID in `datasetIds`.
2. IF node → the run's `OUTPUT.gate` equals `pass`.
3. True branch: import the clean rows. False branch: alert with `OUTPUT.topIssues`.

## Use from the Apify API

```bash
curl -X POST "https://api.apify.com/v2/acts/dataengine~dataset-quality-gate/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d @datasets/lead-list-input.json
```

Use `dataengine~ai-crash-simulator` and `n8n/order-workflow-input.json` for the simulator. `$APIFY_TOKEN` is your own token from Apify Console; never commit it.

## Use from AI agents (MCP)

Add the Apify MCP server with both Actors:

```
https://mcp.apify.com/?tools=dataengine/dataset-quality-gate,dataengine/ai-crash-simulator
```

## Pricing

The Actors use pay-per-event pricing. See each Actor's Pricing tab in Apify Store for current prices and plan discounts.

## License

The examples and documentation in this repository are MIT-licensed. The Actors themselves are commercial products on Apify.

## Feedback

Open an issue in this repository or on the Actor's Issues tab in Apify Store.
