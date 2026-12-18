# B2B Hiring Intent Finder

Track open and closed roles and technology signals from authorized Greenhouse, Lever and Ashby boards.

- [Open in Apify](https://apify.com/dataengine/b2b-hiring-intent-finder)
- [Free demo](input.json)
- [Synthetic output](output.json) and [CSV](results.csv)
- [Importable n8n workflow](n8n.json)
- [Live input template](live-input.json) with fictional companies. Replace them with boards you are authorized to monitor. A completed live check is billed.

## Live input

Set `"demo": false` and `"authorized": true`. An input that has other fields but no `demo` key also runs live.

| Field | Rules |
|---|---|
| `companies` | 1–8 objects (required for a live run) |
| `companies[].name` | **Required.** Display name, 1–180 characters. It is returned as `company` in the output |
| `companies[].website` | **Required.** Official `https://` website, without a query string |
| `companies[].provider` + `companies[].board` | Give both together. `provider` is one of `greenhouse`, `greenhouse-eu`, `lever`, `lever-eu`, `ashby`. `board` is the board slug (`A-Z a-z 0-9 _ . -`, 1–100 characters), e.g. `acme` in `job-boards.greenhouse.io/acme` |
| `companies[].careerUrl` | Use it instead of `provider` + `board`. It is either a supported ATS board URL, or a careers page on the company's own website that links to exactly one ATS board. If you give none of the three, `website` + `/careers` is used |
| `focus` | Up to 9 of: `AI Automation`, `n8n`, `RAG`, `Python Backend`, `React / Next.js`, `E-commerce`, `Data Engineering`, `DevOps`, `CRM integrations`. A role must match at least one. `relevance` is the share of chosen categories that match |
| `countries` | Up to 32 ISO alpha-2 codes, e.g. `DE`, `GB`. Roles with an unknown or multi-country location are left out when this filter is set |
| `keywords` | Up to 12 terms of 2–64 characters. Matched case-insensitively against the title and source text |
| `state` | `OUTPUT.state` from the previous delivered run with the same companies and filters |

No other keys are accepted inside a company object.

## Configure n8n

Import the workflow and attach an Apify Header Auth credential. Start with the manual demo.
For your own authorized sources, put the input in Configure and keep one workflow per watchlist.
Enable the schedule after validating the input and commit the checkpoint after delivery.

Price: $0.50 per completed check.
