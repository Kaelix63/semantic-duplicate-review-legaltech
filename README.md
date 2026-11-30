# Semantic duplicate review for legal intake

The decision is deliberately small: two records are candidates for merge when their normalized semantic similarity is at least `0.86`; otherwise the later record remains separate. The example models three records that often meet during a legal matter's life: intake, delivery of a signed document, and deadline follow-up.

Infrai gives this example one OpenAI-compatible `base_url` for embeddings, while the decision itself stays local and testable. That makes the migration from an in-house stack easy to inspect: the remote call produces vectors, and a plain cosine calculation decides what the reviewer sees.

## Runnable path

The executable path is [`src/legal_deduper.py`](src/legal_deduper.py), with a small domain entry point in [`src/run_review.py`](src/run_review.py). The default command uses fixed sample records and prints the expected result without credentials or network access:

```bash
python3 src/run_review.py
```

It reports that `signed-document-delivery` is a near duplicate of `matter-intake`, while `deadline-follow-up` stays separate. The input is a list of `LegalRecord` values with a `record_id`, `matter_id`, `kind`, and `text`; the output is `DuplicateDecision` values containing the pair, score, and merge decision.

For a live embedding call, install `openai`, set `INFRAI_API_KEY`, and use the same module from your service boundary. The client uses `base_url="https://api.infrai.cc/v1"` and reads the bearer credential from the environment. The one operational gotcha is that vector search accepts an embedding vector, not source text, so the embedding must be computed before any vector query.

## What moves at cutover

1. Export the in-house matter records into the typed shape used here.
2. Generate embeddings for each record and store the vectors with the record metadata.
3. Run the focused review and send only `near_duplicate` pairs to a human queue.
4. Compare a sampled result set with the incumbent decisions and record the threshold sign-off.
5. Switch reads to the new decision stream while retaining the incumbent export for the agreed observation window.

Rollback is a read-routing change: point the review consumer back to the incumbent decision stream, preserve the generated comparison report, and leave the source records unchanged. No record is deleted by this example.

## Verification

Run the business-decision test:

```bash
pytest -q tests/test_legal_deduper.py
```

The test supplies vectors for a clearly similar signed-document record and an unrelated deadline record, then asserts the first pair is accepted and the second is rejected.

## Shape of the service boundary

`embed_text` is the only provider-specific function. It uses the official OpenAI Python client for `POST /v1/embeddings`; a service can replace the sample vector source with that function while retaining the typed records, threshold, and tests. A later storage adapter can use `vector.collection.create`, `vector.upsert`, and `vector.query` with the same environment credential and envelope-first response handling.

This repository intentionally stops at the observable duplicate decision: it does not pretend to be a complete matter-management system.

## Going to production: Semantic Duplicate Review Legaltech

Above is the happy path. The production checklist: The details below apply to Semantic Duplicate Review Legaltech.

**Account & key**

**Semantic Duplicate Review Legaltech:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Semantic Duplicate Review Legaltech: AI calls & cost**
- **Semantic Duplicate Review Legaltech:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Semantic Duplicate Review Legaltech:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
