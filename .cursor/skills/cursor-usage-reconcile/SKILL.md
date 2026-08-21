---
name: cursor-usage-reconcile
description: >-
  Reconciles Cursor dashboard usage exports (CSV/panel) with TCC pilot harness
  token records. Use when the user pastes Included usage lines, exports usage
  CSV, mentions painel Cursor, pool snapshot, service_total_tokens,
  sdk_total_tokens, case-end reconcile, or PANEL_RECONCILE_POLICY.
---

# Cursor usage reconcile (TCC pilot)

Authority for cadence: `docs/PANEL_RECONCILE_POLICY.md`.

After real-case-01 A–D (**16 phases**, exact harness↔panel match), the harness is
the **scientific token source per job**. Do **not** block the next condition on
line-by-line panel paste unless an anomaly rule fires.

## Security (mandatory)

- **Never** store, commit, log, or reuse browser cookies, `WorkosCursorSessionToken`,
  JWTs, or `CURSOR_API_KEY` from chat pastes.
- If the user pastes a curl with `-b` cookies: refuse to replay it; tell them to
  **revoke/rotate the session** and export CSV via the dashboard UI instead.
- Prefer a **downloaded CSV** under `artifacts/` (gitignored) or pasted summary
  fields (pool %, Included, model label) — no auth headers.

## Canonical metrics

| Name | Formula / source | Role |
|------|------------------|------|
| `service_total_tokens` | `input_tokens + output_tokens` | **Scientific** (= panel Total) |
| `sdk_total_tokens` | native SDK `total_tokens` | Audit only |
| Identity | `service + cache_write + cache_read == sdk_total` | Internal accounting |
| Panel pool % | dashboard | Case start/end snapshot |
| Panel Included / Max Mode / model UI | dashboard | Billing sanity |

Do **not** use a fixed 2× ratio.

## When to reconcile deeply

| Trigger | Action |
|---------|--------|
| End of a **case** (4 conditions done) | Optional CSV / component check vs harness sums; pool snapshot |
| Start of a **case** | Pool snapshot only |
| `token_stop_triggered`, non-Included, Max Mode≠No, model/params change, accounting invalid | **Immediate** full reconcile before next spend |
| Normal job success/failure | Classify from harness; continue when GO |

## Per-job agent workflow (default)

1. Read `results/raw/.../record.json`.
2. Confirm `token_accounting_valid` (or compute identity).
3. Record `service_total_tokens` (+ components) in classification docs.
4. Do **not** demand panel rows.
5. Stop before next condition until user GO (protocol unchanged).

## Case-end / anomaly workflow

1. User provides CSV path or pool summary (no cookies).
2. Optional:

```bash
python .cursor/skills/cursor-usage-reconcile/scripts/reconcile_usage.py \
  --record results/raw/<run_id>/record.json \
  --csv artifacts/usage-export.csv
```

3. Update `docs/BUDGET.md` pool table + `EXECUTION_LOG.md`.
4. Commit docs only when asked.

## Export URL note

`https://cursor.com/api/dashboard/export-usage-events-csv?...&strategy=tokens` is
browser-authenticated. Agent must not curl with pasted cookies.
