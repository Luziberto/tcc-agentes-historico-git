---
name: cursor-usage-reconcile
description: >-
  Reconciles Cursor dashboard usage exports (CSV/panel rows) with TCC pilot
  harness token records after experimental runs. Use when the user pastes
  Included usage lines, exports usage CSV, mentions painel Cursor, Cache Read,
  service_total_tokens, sdk_total_tokens, or asks to reconcile tokens after
  tcc-pilot run/evaluate.
---

# Cursor usage reconcile (TCC pilot)

After each counted experimental unit (`tcc-pilot run` + `evaluate`), reconcile
the Cursor usage panel / CSV export with the harness `record.json` **before**
authorizing the next condition.

## Security (mandatory)

- **Never** store, commit, log, or reuse browser cookies, `WorkosCursorSessionToken`,
  JWTs, or `CURSOR_API_KEY` from chat pastes.
- If the user pastes a curl with `-b` cookies: refuse to replay it; tell them to
  **revoke/rotate the session** and export CSV via the dashboard UI instead.
- Prefer a **downloaded CSV** under `artifacts/` (gitignored) or pasted **token
  rows only** (no auth headers).

## Canonical metrics (do not confuse)

| Name | Formula / source | Role |
|------|------------------|------|
| `service_total_tokens` | `input_tokens + output_tokens` | **Canonical** vs panel Total; drives `token_stop_threshold` |
| `sdk_total_tokens` | native SDK `total_tokens` | Audit only |
| Identity check | `service + cache_write + cache_read == sdk_total` | Accounting valid |
| Panel Total | export / UI “Total Tokens” | Must equal `service_total` per job |
| Panel Cache Read / Write / Output | export columns | Must match harness components exactly |

Do **not** use a fixed 2× ratio. Cache-heavy jobs inflate SDK total and UI % less than raw token counts suggest.

Luna list-price estimate (descriptive only; panel pool is authoritative):

```
uncached_input = input - cache_read - cache_write
usd ≈ uncached*(0.20/1e6) + cache_write*(0.25/1e6) + cache_read*(0.02/1e6) + output*(1.20/1e6)
```

## How the user obtains the CSV (no agent login)

1. Open `https://cursor.com/dashboard/usage` while logged in.
2. Export usage for the experiment window. Endpoint shape (auth via browser session only):

   `https://cursor.com/api/dashboard/export-usage-events-csv?startDate=<ms>&endDate=<ms>&strategy=tokens`

3. Save the file as e.g. `artifacts/usage-export-YYYYMMDD.csv` (directory is gitignored).
4. Tell the agent the path **or** paste the four (or N) Included rows for the job.

Expected CSV/panel fields (names may vary slightly):

- Date / time
- Kind / Cost status → expect `Included`
- Model → expect `gpt-5.6-luna-medium` for this pilot
- Max Mode → expect `No` (not the same as `context=272k`)
- Input (w/ Cache Write), Input (w/o Cache Write), Cache Read, Output Tokens, Total Tokens

## Agent workflow after each unit

1. Load harness record: latest under `results/raw/*-<CASE>-<COND>-luna-r1-*/record.json`
   (or the run id the user names).
2. Read:
   - `total_tokens.{input,output,cache_read,cache_write,total}`
   - `service_total_tokens` / `sdk_total_tokens` if present
   - `model_params`, `token_stop_triggered`, phases
3. Match panel rows to phases by **Total Tokens** == phase `input+output`
   (order may be newest-first in the UI).
4. Assert exact equality for job sums:
   - panel Σ Total == service_total
   - panel Σ Cache Write == cache_write_tokens
   - panel Σ Cache Read == cache_read_tokens
   - panel Σ Output == output_tokens
   - panel Σ (In+CW + In−CW + Cache Read) == input_tokens
5. Optional helper (offline, no network):

```bash
python .cursor/skills/cursor-usage-reconcile/scripts/reconcile_usage.py \
  --record results/raw/<run_id>/record.json \
  --csv artifacts/usage-export.csv
```

6. Update docs (same pattern as prior units):
   - `docs/EXECUTION_LOG.md` panel table “EXACT”
   - unit classification doc if any
   - `docs/BUDGET.md` pool % if researcher reports it
7. Commit docs only when asked (or when the user says the reconcile is validated).
8. **Stop** — do not start the next condition until GO.

## Classification reminder

Reconciliation is orthogonal to scientific outcome (`valid_success` /
`valid_failure`). Token match does not change V×2/F×2 results.

## Export URL note

The `export-usage-events-csv` URL is a **browser-authenticated** dashboard API.
The agent must not curl it with pasted cookies. User downloads → agent analyzes.
