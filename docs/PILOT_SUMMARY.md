# Pilot summary — harness and real-case packaging

Formal close of the **infrastructure pilot**. This document consolidates executions, harness failures, fixes, tokens/costs, and packaging readiness. It does **not** authorize the experimental sample.

## Status at close

| Field | Value |
|-------|-------|
| `pilot_execution` | completed |
| `case_packaging_template` | validated |
| `real_case_01_freeze_readiness` | GO |
| `experimental_sample_frozen` | false |
| `analysis_inclusion` (all pilot runs) | false |
| Tag | `pilot-complete-v1.0` |

**Hard stops still in force until a later phase:** no experimental A/rep1; no sample freeze; no `experiment-baseline-v1.0` until the full case set, repetition plan, and A–D order are approved.

## What the pilot validated

1. **Harness path (synthetic):** agent → controlled tools → write under `.tcc_generated_tests/` → Docker V/F → behavioral evaluate.
2. **Cost/token recording:** SDK tokens + settled/null charged fields; panel reconciliation for included pool.
3. **Real-case packaging template:** offline audit of PyJWT / CVE-2022-29217 as `real-case-01` with dual verdicts GO / GO and `analysis_inclusion=false`.

## Harness lineage (tags preserved)

| Tag | Commit | Role |
|-----|--------|------|
| `pilot-harness-v0.2` | `489b6fa` | Docker UID readability; no local `idempotency_key` |
| `pilot-harness-v0.3` | `83938c4` | `tools` allowlist includes `mcp`; settlement null when unsettled |
| `pilot-harness-v0.3.1` | `98305cf` | docs + tool-probe record (does not move `v0.3`) |
| `pilot-complete-v1.0` | (this close) | pilot completed; packaging template validated |

Prompts frozen throughout at  
`prompts_sha256 = c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`.  
Model for pilot Luna runs: `gpt-5.6-luna`.

## Executions (chronological)

| Id | Classification | Tokens (SDK) | Charged / settled | Analytical use |
|----|----------------|--------------|-------------------|----------------|
| A-preflight-001 | `excluded_harness_idempotency` | — (no model) | US$ 0 | excluded |
| A-smoke-001 | `excluded_harness_tool_policy` | 91 851 | unavailable / `settled=false` | excluded |
| tool-probe-001 | infrastructure preflight | 25 369 | unavailable / `settled=false` | excluded |
| A-pilot-e2e-001 | `pilot_valid_pass` | 143 843 | unavailable / `settled=false` | excluded (synthetic) |
| real-case-01-audit-001/002 | packaging audit (0 model calls) | 0 | n/a | packaging only |

Synthetic-path SDK total (smoke + probe + e2e) ≈ **261 063** tokens.  
Internal harness `r1` / `pilot_repetition: 1` on e2e is **not** experimental A/rep1.

Detail: `docs/EXECUTION_LOG.md`.

## Harness failures and corrections

| Failure | Cause | Fix |
|---------|-------|-----|
| A-preflight-001 | `idempotency_key` unsupported by local Cursor SDK runtime | Removed from local runner path (`pilot-harness-v0.2`) |
| A-smoke-001 | custom tools not offered; `tools` allowlist omitted `mcp` | Allowlist includes `mcp`; controlled builtins (`pilot-harness-v0.3`) |
| Cost ambiguity | `settled=false` with misleading zeros | Record charged cost as `null` when unsettled |

`tool-probe-001` confirmed Python callback + nonce (not text-only acknowledgement) before e2e.

## Tokens and cost (pilot close)

| Source | Observation |
|--------|-------------|
| SDK synthetic path | ~261k tokens |
| Cursor panel sample (5 rows, 02:15–02:22) | ~86k tokens; status **Included** |
| Included pool observed | US$ 20; ~1% consumed; residual ≈ US$ 19.80 |
| Methodological US$ 41 plan | aspirational study ceiling; not equal to visible included pool |

Do not equate SDK token totals with panel line sums. Preserve both. Full table: `docs/BUDGET.md`.

## Real-case packaging (`real-case-01`)

| Field | Value |
|-------|-------|
| Candidate | CVE-2022-29217 / PyJWT |
| `semantic_case_verdict` | GO |
| `experimental_freeze_readiness` | GO |
| `analysis_inclusion` | false |
| `enabled` in public sample | false |
| Canonical package | `cases/private/real-case-01/` |
| `package_content_sha256` | `5903b5b950705fc38af80ede7ae7345e2867cc799bac4f776259960f680ed265` |
| Audit report | `docs/REAL_CASE_01_AUDIT.md` |

Template validated: immutable base digest, resource limits, private oracle, functional `-rs` skip evidence, history truncation + `git fsck`, documented package hash. **No Luna / no V×F re-run required at close** unless technical package files change.

## Conclusion

The pilot is **officially closed**: the execution path works, harness defects found in smoke were corrected and re-validated, costs/tokens were recorded with panel reconciliation, and real-case packaging is freeze-ready as a **template** while remaining outside the experimental sample.

## Next phase (separate)

1. Select remaining real cases (CWE-diverse; not only path traversal / this CVE).
2. Freeze the full experimental sample.
3. Define repetitions and A–D order.
4. Create annotated tag `experiment-baseline-v1.0` only after that freeze.
5. Only then authorize experimental A/rep1 (and further cells) under budget controls.

Until then: **no Luna for experimental cells**, **no sample enablement**, **do not move** prior harness tags.
