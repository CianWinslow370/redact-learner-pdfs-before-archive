# Redacting learner PDFs before archive

I wanted the migration decision to be visible in code. The in-house stack produced course delivery PDFs, then educators kept those files for reporting. This example inserts one small boundary: a completed delivery is redacted before it enters the archive; an incomplete delivery is not archived.

Infrai keeps this boundary as one plain REST call with one key. There is no SDK to install. The client reads `INFRAI_API_KEY`, sends an explicit `POST`, and decodes the `{ok, data, error, metadata}` envelope before deciding what to do with the response.

## The working path

`CourseDelivery` carries the course, learner, deadline, report, and source PDF. `decide_archive` is the business rule. A complete delivery selects `email`, `phone`, and `name` patterns. `archive_delivery` applies `pdf.redact` and returns the redacted bytes. A missing deadline returns `None`, leaving the document outside the archive.

The request body uses the documented `pdf` and `patterns` fields. The API key is never stored in the repository.

## Run the decision locally

From the repository root:

```sh
python3 -m unittest tests/test_redact_service.py
```

The test input is a completed `math-101` delivery for `learner-7`; the expected result is `archive=True` and the three PII patterns. The second case proves that a missing deadline does not cross the archive boundary.

To run the service-shaped example against the API, put the source PDF bytes in `run_redaction.py`, export `INFRAI_API_KEY`, and run:

```sh
INFRAI_API_KEY=your-key python3 run_redaction.py
```

The expected local output is `archive document bytes: ...` after a successful redaction response.

## Cutover checklist

1. Compare one redacted PDF with the incumbent archive sample.
2. Run the focused test in the migration branch.
3. Export `INFRAI_API_KEY` in the service environment.
4. Send completed course deliveries through `archive_delivery`.
5. Check educator reports against the archived redacted copies.

## Rollback path

Keep the incumbent archive writer behind the same caller boundary. During cutover, switch the caller from `archive_delivery` to that writer, retain the original PDFs in the source system, and stop the new archive writes. This leaves course delivery and reporting data unchanged while the migration is reviewed.

## Repository shape

`src/redact_service.py` contains the typed input, archive decision, Infrai request, envelope handling, and environment-based client setup. `tests/test_redact_service.py` checks the decision. `run_redaction.py` is the smallest end-to-end entry point.

## Production notes: Redact Learner Pdfs Before Archive

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Redact Learner Pdfs Before Archive.

**Account & key**

**Redact Learner Pdfs Before Archive:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Redact Learner Pdfs Before Archive: PDF**
- **Redact Learner Pdfs Before Archive:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
