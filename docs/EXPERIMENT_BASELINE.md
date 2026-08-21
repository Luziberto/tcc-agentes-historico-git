# Experiment baseline v1.0 — sample freeze

Tag: **`experiment-baseline-v1.0`**  
Freeze file: `config/sample_freeze_v1.0.json`  
Prior immutable tag: `pilot-complete-v1.0`

| Field | Value |
|-------|-------|
| `experimental_sample_frozen` | **true** |
| `sample_id` | `methodological-real-min-v1` |
| Cases | `real-case-01`, `real-case-02`, `real-case-03` |
| `counts_toward_article` (main n≈30) | **false** (methodological real pilot) |
| `experimental_repetitions` | **1** |
| Model | `luna` / `gpt-5.6-luna` |
| `prompts_sha256` | `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c` |
| First authorized unit | **real-case-01 / A / luna / experimental_repetition=1** |
| Luna executed at freeze | **no** (`model_calls_during_freeze=0`) |

## Sample

| Id | CWE (private) | Package hash (prefix) | Audit |
|----|---------------|----------------------|-------|
| real-case-01 | CWE-327 | `5903b5b9…` | `docs/REAL_CASE_01_AUDIT.md` |
| real-case-02 | CWE-79 | `bb261202…` | `docs/REAL_CASE_02_AUDIT.md` |
| real-case-03 | CWE-601 | `cb8e034a…` | `docs/REAL_CASE_03_AUDIT.md` |

Public descriptors: `cases/public/cases.json` (no CVE/GHSA).  
Private oracles template: `cases/private/oracles.example.json` → copy to gitignored `oracles.json`.

## Counterbalanced A–D order (Latin square by case)

| Case | Order |
|------|-------|
| real-case-01 | A → B → C → D |
| real-case-02 | B → C → D → A |
| real-case-03 | C → D → A → B |

Seed: `20260820`. Conditions defined in `config/experiment.json`.

## Hypotheses (pre-registered)

- **H_main:** history and/or multi-agent orchestration increases executable security-test success vs single+snapshot.
- **H_history / H_orchestration / H_interaction:** as in `config/sample_freeze_v1.0.json`.
- Scope: methodological calibration; not powered alone for definitive article claims.

## Metrics

- **Primary:** `success` (V fail×2, F pass×2, deterministic, no production edits, no leak/cheat).
- **Secondary:** tokens, raw/charged cost, tools, time, failure category, test size (full list in freeze file).

## Limits

| Limit | Value |
|------|-------|
| max raw cost / job | US$ 2.50 |
| max total tokens / job | 250 000 |
| phases / job | 4 |
| Docker | network none; 1 CPU; 1g; 128 PIDs; 180s; read-only; UID 65534 |
| parallelism | 1 job |

## Budget at freeze

Panel reconciliation (2026-08-21, 02:15–02:22): included pool ~US$20, ~1% used, residual ~US$19.80; synthetic SDK ~261k tokens (`analysis_inclusion=false`).

**Reconfirm the Cursor panel immediately before A/rep1.** Do not treat `settled=false` / null charged as free capacity.

## Gate after this tag

1. Ensure local `cases/private/oracles.json` exists (from example) and mirrors/images are present.
2. Explicitly confirm spend.
3. Run **only** `real-case-01` / condition **A** / `luna` / `experimental_repetition=1`.
4. **Stop** for token/cost review before B–D or other cases.

Do **not** move `pilot-complete-v1.0` or this baseline tag after creation.
