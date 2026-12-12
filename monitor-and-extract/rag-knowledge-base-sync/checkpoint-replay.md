# Save an n8n checkpoint after the write

Suppose an n8n workflow reads a list of changed documents, sends updates to a search index, and saves a cursor. The first nine writes work. The tenth returns HTTP 503. If the workflow saves the source cursor anyway, the tenth document may stay stale until someone spots it.

Make the cursor mean “everything up to here has been applied.” That puts the state write after the downstream acknowledgement.

## Start with a single batch

Use a synthetic batch with one upsert and one delete. Give every operation a stable document ID and, when the source provides it, an ordered revision.

```json
{
  "sourceCursor": "batch-042",
  "operations": [
    {"documentId": "shipping", "revision": 17, "kind": "upsert"},
    {"documentId": "legacy-returns", "revision": 11, "kind": "delete"}
  ]
}
```

In n8n, read your stored cursor, fetch changes, and split the operations into items. Apply each operation and collect the acknowledgements. Save the new cursor only after every required write returned success. An HTTP node configured to continue on error needs an explicit branch that prevents a failed item from reaching the checkpoint node.

A missing page on an incomplete source fetch does not prove the document was deleted. Emit a delete only when the source gives you an explicit tombstone or when your source contract makes an authoritative complete snapshot available for reconciliation.

## Design for a replay after the last write

The workflow can still stop after the search index accepted the batch and before the cursor was saved. The next execution will see the same operations.

Use an idempotent upsert keyed by the stable document ID. If the sink can enforce a version condition, reject writes older than the last accepted revision. Keep the last revision for deletes as well, so an older replay cannot recreate a deleted document. The delete path should treat a missing record as success only when that matches your sink’s contract.

If multiple executions can process the same source at once, serialize them or use an atomic compare-and-set on the checkpoint so a slower execution cannot overwrite a newer cursor. This checkpoint pattern still requires a replay-safe sink.

## Three failure cases worth walking through

| Failure | Expected checkpoint | Expected recovery |
| --- | --- | --- |
| One update returns HTTP 503 | Stays on the previous batch | Retry the uncommitted batch. Acknowledged upserts can be applied again. |
| The workflow stops after all writes | Stays on the previous batch | Replay the same operations. The sink ends in the same state. |
| A source page times out | Stays on the previous batch | Resume the fetch. A partial snapshot produces no inferred deletes. |

Start with a manually triggered run and inspect the stored cursor before you enable the schedule. A successful demo is the whole replay producing the correct final state, including the deletion.

*This article was drafted with AI assistance. The examples are synthetic.*

[Workflow and synthetic files](./README.md)
