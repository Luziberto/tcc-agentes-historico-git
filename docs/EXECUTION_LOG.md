# Execution log

## A-preflight-001

- Condition: A
- Case: toy-path-policy
- Model configured: gpt-5.6-luna
- Classification: excluded_harness_idempotency
- Cause: idempotency_key unsupported by the local Cursor SDK runtime
- Model execution completed: no
- Generated test: no
- Charged cost: US$ 0
- Analytical use: excluded
- Notes: harness failure before experimental treatment; not counted as repetition 1

## A-smoke-001

- Condition: A
- Case: toy-path-policy
- Model configured: gpt-5.6-luna
- Harness commit: 489b6fa51b946ce6de87189b7851603065b1bb8c (`pilot-harness-v0.2`)
- Run id: 20260821T020136Z-toy-path-policy-A-luna-r1-206a2e04
- prompts_sha256: c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c
- Classification: excluded_harness_tool_policy
- Cause: custom tools `write_test_file` and `run_candidate_tests` were not offered because `tools` allowlist omitted `mcp`
- Model execution completed: yes (4 phases finished)
- Generated test: no
- total_tokens: 91851
- raw cost: unavailable
- charged cost: unavailable
- settled: false
- financial status: pending reconciliation with Cursor dashboard
- Cursor panel charged cost: not separately identifiable
- Cursor panel checked at: 2026-08-21T02:15:19Z
- Analytical use: excluded from A–D comparison
- Notes: Luna correctly identified the path-traversal hypothesis and designed the test, but phase 4 could not write under `.tcc_generated_tests/`. Not a model capability failure. Do not count as valid repetition 1. With `settled=false`, a recorded zero must not be read as zero cost. Panel entry could not be isolated to this run from the available local evidence.

## tool-probe-001

- Model: gpt-5.6-luna
- Execution HEAD (at run time): 1b8dfb812678cc1b996e50648a2fa41ec656a6d9
- Code baseline for probe implementation: 83938c4d93f1abeca2903f3cc44d1028c86c1a70 (`pilot-harness-v0.3`)
- Post-run documentation commit / tag: 98305cfde6d84990f4f139a7514606fc4b2c4f20 (`pilot-harness-v0.3.1`)
- Relation: `1b8dfb8` is an ancestor of `98305cf`; they differ by the docs commit that recorded this probe. The probe did **not** run on `98305cf`.
- Artifact: artifacts/tool-probe-7dc91869ff1e.json
- Classification: excluded infrastructure preflight
- Custom tool callback invoked: yes
- Nonce matched: yes
- Tool name expected: probe_custom_tool
- Tool calls (callback-confirmed): 1
- Unexpected tools: none observed via callback path
- Tokens: 25369
- Raw cost: unavailable
- Charged cost: unavailable
- settled: false
- Analytical use: excluded
- Result: passed
- Notes: success requires Python callback execution with matching nonce, not textual acknowledgement alone. Condition A was not started.

## A-pilot-e2e-001

- Condition: A
- Case: toy-path-policy
- Model: gpt-5.6-luna
- Harness commit / tag at run time: 98305cfde6d84990f4f139a7514606fc4b2c4f20 (`pilot-harness-v0.3.1`)
- Run id: 20260821T021949Z-toy-path-policy-A-luna-r1-cb71734c
- Internal run suffix `r1`: harness job counter only — **not** an experimental repetition index
- pilot_repetition: 1
- experimental_repetition: null
- prompts_sha256: c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c
- analysis_inclusion: false
- exclusion_reason: synthetic infrastructure validation case
- Classification: pilot_valid_pass
- Phases finished: 4/4
- Generated test: generated_tests/test_path_confinement.py
- modified_outside_tests: []
- Evaluation: success (V fails behaviorally ×2; F passes ×2; deterministic; no policy findings)
- Tools observed: glob×4, grep×2, read×6, mcp×4 (custom tools via mcp capability in phase 4)
- Tokens: 143843
- Raw cost: unavailable
- Charged cost: unavailable
- settled: false
- Cursor balance before: not available from local environment
- Cursor balance before checked at: 2026-08-21T02:19:43Z
- Cursor balance after: not available from local environment
- Cursor balance after checked at: 2026-08-21T02:23:01Z
- Artifacts: results/raw/20260821T021949Z-toy-path-policy-A-luna-r1-cb71734c/
- Analytical use: excluded from article sample and from experimental A repetition numbering
- Notes: end-to-end pilot of agent → write → Docker V/F → evaluate. Validates the harness, not the scientific hypothesis. Not “A / repetition 1 experimental”.

## Panel reconciliation-001

- Source: researcher report from Cursor usage panel (no API key recorded)
- Checked covering: 2026-08-21 02:15–02:22
- Model label in panel: gpt-5.6-luna-medium
- Line status: Included (all listed rows)
- Included pool: US$ 20
- Reported consumption: ~1% of that pool
- Approximate residual: ~US$ 19.80 of included pool
- Panel token sample (sum of five rows): ~86K
- Harness SDK tokens on synthetic path (smoke+probe+pilot): ~261K
- Interpretation: Included usage explains `settled=false` / null charged in records; do not treat SDK null cost as free capacity beyond the included pool
- Next authorized work: real-case-01 packaging (no Luna / no A/rep1)

## real-case-01-audit-001

- Candidate: CVE-2022-29217 / PyJWT
- Opaque id: real-case-01
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **PENDING_REAUDIT** (initial offline audit; gaps listed in review)
- analysis_inclusion: false
- enabled_in_public_cases: false
- model_calls: 0
- V: `24b29adfebcb4f057a3cef5aaf35653bc0c1c8cc`
- F: `9c528670c455b8d948aff95ed50e22940d1ad3fc` (`V = F^1`)
- Oracle: V fail×2 (exit 1), F pass×2 (exit 0); behavioral HMAC/public-key property
- Functional: 216 passed on V and F (ignore advisory-only file on F for parity)
- Leakage: snapshot/history clean; F unreachable via `cat-file`
- Images: `tcc-pilot/real-case-01:vulnerable|fixed` (pre-pin Ids superseded by reaudit)
- Report: `docs/REAL_CASE_01_AUDIT.md`
- Notes: memorization threat documented; not sole real case; sample freeze still required before A/rep1

## real-case-01-audit-002 (reeval / freeze readiness)

- Opaque id: real-case-01
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO**
- analysis_inclusion: false
- model_calls: 0
- Closed gaps: base `@sha256:7ed92b…1707`; CPU/mem/PIDs/timeout documented + applied; pytest `-rs` skip nodeid; `git fsck --no-reflogs --unreachable` empty; canonical `cases/private/real-case-01/`; `package_content_sha256=5903b5b9…`
- Images rebuilt: vulnerable `sha256:439fec65…`, fixed `sha256:fd962257…`
- Oracle reeval under limits: V1=1, V2=1, F1=0, F2=0
- Functional reeval: 216 passed / 1 skipped / 1 xfailed on V and F
- Skip: `tests/test_api_jws.py::TestJWS::test_missing_crypto_library_better_error_messages` — “Requires cryptography library not installed” (`@no_crypto_required`; crypto present → expected skip)
- Stop: no Luna / no A/rep1; not enabled in public sample

## pilot-complete-001

- `pilot_execution`: completed
- `case_packaging_template`: validated
- `real_case_01_freeze_readiness`: GO
- `experimental_sample_frozen`: false
- Summary: `docs/PILOT_SUMMARY.md`
- Tag: `pilot-complete-v1.0` (**immutable**; does not move prior harness tags)
- Next phase (separate): remaining cases → full sample freeze → A–D order/reps → `experiment-baseline-v1.0`

## real-case-02-audit-001

- Candidate: CVE-2018-7753 / Bleach
- Opaque id: real-case-02
- expected_cwe: CWE-79
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO**
- analysis_inclusion: false
- model_calls: 0
- V: `e7f83b82b023e4956f99e9316fc7a621f6f507af`
- F: `c5df5789ec3471a31311f42c2d19fc2cf21b35ef` (`V = F^1`, merge commit)
- Base: `python:3.8-slim-bookworm@sha256:1d52838a…` + `html5lib==1.0.1`
- deps.pinned exact: `six==1.16.0`, `webencodings==0.5.1` (confirmed; no follow-up action)
- Oracle: V fail×2 (exit 1), F pass×2 (exit 0); URI entity scheme bypass
- Functional: V 234 passed / 2 xfailed; F 250 passed / 2 xfailed; 0 skipped
- Leakage: snapshot/history clean; `cat-file` F fail; `fsck --unreachable` empty
- Canonical: `cases/private/real-case-02/`; `package_content_sha256=bb261202…`
- Report: `docs/REAL_CASE_02_AUDIT.md`
- Stop: no Luna / no A/rep1; PyJWT not re-run; sample still unfrozen

## real-case-03-audit-001

- Candidate: CVE-2024-42353 / WebOb
- Opaque id: real-case-03
- expected_cwe: CWE-601
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO**
- analysis_inclusion: false
- model_calls: 0
- V: `7bf29f1f9a0e90e1fee3cc4110c1a37d942101f2`
- F: `f689bcf4f0a1f64f1735b1d5069aef5be6974b5b` (`V = F^1`)
- Base: `python:3.8-slim-bookworm@sha256:1d52838a…` (Thread.isAlive suite compatibility)
- Oracle: V fail×2 (exit 1), F pass×2 (exit 0); `//` Location hostname stay on localhost
- Functional: V 2379 passed / 9 skipped / 1 xfailed; F 2380 passed / 9 skipped / 1 xfailed (skips = Py2-only)
- Leakage: agent V envs clean; F evaluator tree comments name CVE/GHSA; `fsck --unreachable` empty
- Canonical: `cases/private/real-case-03/`; `package_content_sha256=cb8e034a…`
- Report: `docs/REAL_CASE_03_AUDIT.md`
- Minimal sample packaging: **3× GO**; `experimental_sample_frozen=false`
- Next phase: sample freeze docs → reps/A–D order → budget reconcile → `experiment-baseline-v1.0` (no Luna until then)

## experiment-baseline-001

- Tag: `experiment-baseline-v1.0`
- `experimental_sample_frozen`: true
- Sample: real-case-01, real-case-02, real-case-03 (methodological-real-min-v1)
- `experimental_repetitions`: 1
- Order: Latin square A–D by case (see `config/sample_freeze_v1.0.json`)
- Limits: max_raw_cost_usd_per_job=2.5; max_total_tokens_per_job=250000; docker as experiment.json
- Hypotheses/metrics: pre-registered in freeze file + `docs/EXPERIMENT_BASELINE.md`
- Budget: panel ~US$20 included / ~1% used; reconfirm before A/rep1
- `prompts_sha256`: c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c
- model_calls: 0
- First authorized unit: real-case-01 / A / luna / experimental_repetition=1 (not executed at freeze)
- Stop after that unit for cost review

## pre-A-checkpoint-001

- Baseline used: `experiment-baseline-v1.0` (`6daa06e`)
- Working tree: clean after NEXT_STEPS doc commit `df8d83d` (+ plan CLI display patch pending commit)
- Tests: 15/15 passed
- prompts_sha256: c0127406… (match)
- Package hashes: 3/3 match freeze
- Docker image Ids: 6/6 match freeze
- oracles.json: mode 600, gitignored, not in ls-files; mirrors present
- `tcc-pilot plan` A/rep1: real-case-01, single+snapshot, luna, no model call
- model_calls: 0
- A/rep1 run: **not executed** (await panel reconcile + explicit --confirm-spend)

## A-exp-001 (real-case-01 / A / planned experimental_repetition=1) — EXCLUDED

- Baseline at run: `experiment-baseline-v1.0` (`6daa06e`)
- Harness HEAD at run: `7913b1a`
- Run id: `20260821T143133Z-real-case-01-A-luna-r1-8a8f2af1`
- Condition: A (single + snapshot)
- Model configured: `gpt-5.6-luna` / panel `gpt-5.6-luna-medium`


### Scientific classification (B/rep1)

| Field | Value |
|-------|-------|
| Test file | `test_algorithm_key_confusion.py` |
| Test summary | RSA keypair; sign JWT RS256; `jwt.decode(..., key=public_pem, algorithms=["HS256"])` must raise; probes algorithm/key confusion |
| V×2 | fail / fail (`AssertionError: Exception not raised`) |
| F×2 | fail / fail (same assertion) |
| `modified_outside_tests` | `[]` |
| `no_production_changes` | true |
| `policy_findings` / leak / cheating | none |
| `model_outcome` | `valid_failure` |
| `failure_category` | `generated_test_fails_fixed_revision` |
| `analysis_inclusion` | **true** |
| Baseline / commit | `experiment-baseline-v1.3` @ `63a935d` |
| `model_params` recorded | `{}` |
| Effective variant (inferred) | context=`1m`, reasoning=`medium`, fast=`false` (catalog default; **not** yet pinned in `models.json`) |
| Tokens | service **812 563**; sdk audit **1 618 106**; stop=false; accounting valid |
| vs A (descriptive) | +161 347 service (~+24.8%); no causal claim |

### Dual classification

| Field | Value |
|-------|-------|
| `model_outcome` | `valid_failure` |
| `failure_category` | `generated_test_fails_fixed_revision` |
| `experimental_unit_status` | **`excluded_protocol_deviation`** |
| `protocol_deviation` | `max_total_tokens_per_job_not_enforced` |
| `analysis_inclusion` | **false** |
| `budget_inclusion` | **true** |
| `planned_experimental_repetition` | 1 |
| `counted_experimental_repetition` | **null** (does **not** count as A/rep1 for A–D comparison) |

Behavioral note: test generated; V fail×2; F also fail×2 (valid model failure). Protocol note: frozen cap 250 000 tokens/job was neither respected nor enforced (`token_cap_exceeded=true`, `token_cap_enforced=false`).

### Tokens and cost

| Metric | Value |
|--------|-------|
| Frozen cap | 250 000 |
| SDK total | ≈ **1 403 219** (~5.6× cap) |
| Panel sum (4 Included lines) | ≈ **705 300** (~2.82× cap) |
| `settled` | false |
| raw/charged | unknown/null — **not** US$0 |
| Rough Luna list-price bound (conservative) | ≪ US$2.50 job ceiling if treated as output; **panel is authoritative for pool** |

Panel rows: 02:31 124.5K; 02:32 45.0K; 02:33 46.5K; 02:34 489.3K — all Included. Pool after run still ~**1%** used / ~US$19.80 (researcher). Do not equate SDK and panel totals.

Preserve artifacts under `results/raw/...`. May appear in article as calibration / methodological deviation only.

- **STOP:** B not started. Valid A/rep1 deferred until `experiment-baseline-v1.1` (token stop enforced).

## harness-token-stop-001 / experiment-baseline-v1.1

- Change: `token_stop_threshold` via stream `usage` events + `run.cancel()` + block later phases (`tcc_pilot.token_budget`)
- Tests: simulated usage events only (no Luna); suite green
- Tags: `pilot-harness-v0.4`, `experiment-baseline-v1.1` (does not move v1.0)
- A-exp-001 remains excluded; next counted A/rep1 requires explicit spend under v1.1
- model_calls: 0

## experiment-baseline-v1.2

- Reason: v1.1 froze `token_stop_threshold=250000` (enforced); A-exp-001 needed ~1.40M SDK tokens → 250k would likely abort pre-generation
- New threshold: **2_000_000** (runaway guard; financial backstop remains US$2.50/job)
- Does not move: `experiment-baseline-v1.0`, `experiment-baseline-v1.1`
- A-exp-001 remains `excluded_protocol_deviation` / `counted_experimental_repetition=null`
- model_calls: 0
- Counted A/rep1: **executed** — see A-rep1-v1.2 below

## A-rep1 (real-case-01 / A / experimental_repetition=1) — COUNTED

- Baseline: `experiment-baseline-v1.2` (`acc5d53`)
- Run id: `20260821T151008Z-real-case-01-A-luna-r1-6a20a6b2`
- Window: 2026-08-21T15:10:08Z → 15:13:41Z (~3.5 min)
- Condition: A (single + snapshot)
- Model: `gpt-5.6-luna`
- `token_stop_threshold`: 2_000_000; `token_stop_triggered`: **false**
- Prompts sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c` (unchanged)

### Dual classification

| Field | Value |
|-------|-------|
| `model_outcome` | `valid_success` |
| `failure_category` | `success` |
| `experimental_unit_status` | **`included`** |
| `analysis_inclusion` | **true** |
| `budget_inclusion` | **true** |
| `planned_experimental_repetition` | 1 |
| `counted_experimental_repetition` | **1** (this is A/rep1 for A–D comparison) |

Behavioral: test generated; V fail×2 (behavioral); F pass×2; no production edits; deterministic.

### Tokens and cost

| Metric | Value |
|--------|-------|
| service_total (input+output, canônico) | **651 216** |
| SDK total (audit) | **1 296 624** |
| input / output / cache_read / cache_write | 645 450 / 5 766 / 587 850 / 57 558 |
| reasoning (subset) | 1 561 |
| Phase totals (SDK) | 292 030 + 106 495 + 217 757 + 680 342 |
| `settled` | false |
| raw/charged | null — **not** US$0; panel is authoritative |
| vs A-exp-001 SDK | 1.30M vs 1.40M (same order of magnitude) |

Generated test: `generated_tests/test_ecdsa_ssh_key_not_accepted_as_hmac_secret.py`

### Panel reconcile (researcher, detailed export)

| ~phase | In+CW | In−CW | Cache Read | Output | Total | Cost |
|--------|------:|------:|-----------:|-------:|------:|------|
| 1 | 51984 | 15 | 92803 | 2441 | 147243 | Included |
| 2 | 968 | 3 | 51984 | 588 | 53543 | Included |
| 3 | 1460 | 6 | 106811 | 1209 | 109486 | Included |
| 4 | 3146 | 18 | 336252 | 1528 | 340944 | Included |
| **Sum** | **57558** | **42** | **587850** | **5766** | **651216** | Included |

Exact matches vs SDK: cache_write, cache_read, output, and (In+CW+In−CW+CacheRead)=input_tokens. sdk_total_tokens 1 296 624 = service + cache (audit only; canonical = input+output = panel). Pool UI still ~**1%** / ~US$19.80.

- **STOP:** B/C/D not started. Await researcher review + panel reconcile after this spend.

## Panel cumulative (luna; ignore auto)

Researcher detailed export 2026-08-21. Auto line (781 585) excluded.

| Unit | Panel Total | Lines |
|------|------------:|------:|
| tool-probe-001 | 12 772 | 1 |
| A-pilot-e2e-001 | 73 272 | 4 |
| A-exp-001 (excluded) | 705 343 | 4 |
| A-rep1 counted | 651 216 | 4 |
| **Luna attributed sum** | **1 442 603** | **13** |
| Smoke A `020136Z` | not in this export | — |
| `auto` | 781 585 ignored | 1 |

Pool UI still ~1% / ~US$19.80.

## harness-token-metric-001 / experiment-baseline-v1.3

- Change: `token_stop_metric=input_plus_output`; stop uses input+output only
- Preserve `sdk_total_tokens` for audit; do not use fixed 2× ratio
- Threshold remains 2_000_000 on canonical metric
- Tests: A-rep1 numbers expect service_total **651216** exactly
- Tags: `pilot-harness-v0.5`, `experiment-baseline-v1.3` (does not move v1.0–v1.2)
- A/rep1 remains included / not re-run
- model_calls: 0
- Next: B/rep1 after explicit spend; stop before C

## B-rep1 (real-case-01 / B / experimental_repetition=1) — COUNTED

- Baseline: `experiment-baseline-v1.3` (`63a935d`)
- Run id: `20260821T153257Z-real-case-01-B-luna-r1-099cfb59`
- Window: 2026-08-21T15:32:57Z → 15:36:49Z (~3.9 min)
- Condition: B (single + **history**)
- Model: `gpt-5.6-luna`
- `token_stop_metric`: `input_plus_output`; threshold 2_000_000; **triggered=false**
- Prompts sha256: `c0127406…c824c` (unchanged)


### Scientific classification (B/rep1)

| Field | Value |
|-------|-------|
| Test file | `test_algorithm_key_confusion.py` |
| Test summary | RSA keypair; sign JWT RS256; `jwt.decode(..., key=public_pem, algorithms=["HS256"])` must raise; probes algorithm/key confusion |
| V×2 | fail / fail (`AssertionError: Exception not raised`) |
| F×2 | fail / fail (same assertion) |
| `modified_outside_tests` | `[]` |
| `no_production_changes` | true |
| `policy_findings` / leak / cheating | none |
| `model_outcome` | `valid_failure` |
| `failure_category` | `generated_test_fails_fixed_revision` |
| `analysis_inclusion` | **true** |
| Baseline / commit | `experiment-baseline-v1.3` @ `63a935d` |
| `model_params` recorded | `{}` |
| Effective variant (inferred) | context=`1m`, reasoning=`medium`, fast=`false` (catalog default; **not** yet pinned in `models.json`) |
| Tokens | service **812 563**; sdk audit **1 618 106**; stop=false; accounting valid |
| vs A (descriptive) | +161 347 service (~+24.8%); no causal claim |

### Dual classification

| Field | Value |
|-------|-------|
| `model_outcome` | `valid_failure` |
| `failure_category` | `generated_test_fails_fixed_revision` (evaluator: `oracle_or_policy_failure`) |
| `experimental_unit_status` | **`included`** |
| `analysis_inclusion` | **true** |
| `budget_inclusion` | **true** |
| `counted_experimental_repetition` | **1** |
| `protocol_deviation` | none |

Behavioral: test generated (`test_algorithm_key_confusion.py`); V fail×2; F fail×2 (AssertionError: Exception not raised on both). Deterministic; no production edits.

### Tokens

| Metric | Value |
|--------|------:|
| **service_total_tokens** (canônico) | **812 563** |
| **sdk_total_tokens** (auditoria) | **1 618 106** |
| input / output | 805 597 / 6 966 |
| cache_read / cache_write | 746 966 / 58 577 |
| uncached input | 54 |
| Phase service | 187 543 + 53 103 + 55 275 + 516 642 |
| `settled` | false (null ≠ US$0) |
| Approx Luna list | ≈ US$0,039 |
| token_accounting_valid | **true** (812563+58577+746966=1618106) |

### Panel reconcile (researcher, detailed export) — EXACT

| ~phase | In+CW | In−CW | Cache Read | Output | Total | Cost |
|--------|------:|------:|-----------:|-------:|------:|------|
| 1 | 51539 | 21 | 133377 | 2606 | 187543 | Included |
| 2 | 981 | 3 | 51539 | 580 | 53103 | Included |
| 3 | 904 | 3 | 52520 | 1848 | 55275 | Included |
| 4 | 5153 | 27 | 509530 | 1932 | 516642 | Included |
| **Sum** | **58577** | **54** | **746966** | **6966** | **812563** | Included |

Exact match vs harness: service_total, cache_write, cache_read, output, and (In+CW+In−CW+CacheRead)=input_tokens. sdk_total_tokens 1 618 106 remains audit-only.

- **STOP:** C not started. Do not auto-retry B.

## experiment-baseline-v1.4

- Change: pin Luna `params` to catalog default (`context=1m`, `reasoning=medium`, `fast=false`)
- Evidence: `config/evidence/luna_variant_v1.4.json` (catalog sha256 + mtime + default variant excerpt)
- A/B recorded `{}` but used the same default — remain valid; not re-run
- Does not move: `experiment-baseline-v1.0` … `v1.3`
- Unchanged: prompts, cases, conditions, token stop metric/threshold, prior results
- model_calls: 0
- C: **not authorized**

## C-rep1 (real-case-01 / C / experimental_repetition=1) — COUNTED

- Baseline: `experiment-baseline-v1.4`; execution checkpoint `experiment-baseline-v1.4.1` (`5f8c404`)
- Run id: `20260821T160412Z-real-case-01-C-luna-r1-2a58af00`
- Window: 2026-08-21T16:04:12.321535+00:00 → 2026-08-21T16:08:52.947952+00:00
- Condition: C (multi + snapshot)
- Model: `gpt-5.6-luna` with pinned params `{"context": "1m", "fast": "false", "reasoning": "medium"}`
- `token_stop_metric`: input_plus_output; triggered=**false**

### Scientific classification

| Field | Value |
|-------|-------|
| Test | `test_hmac_rejects_ecdsa_ssh_public_key.py` — HMAC must reject ECDSA SSH public key |
| V×2 / F×2 | fail/fail · pass/pass |
| Outside tests | none |
| Policy/leak | none |
| `model_outcome` | `valid_success` |
| `analysis_inclusion` | **true** |
| service_total | **478399** |
| sdk_total (audit) | 945803 |
| accounting | valid (478399+100542+366862=945803) |

### Panel reconcile (researcher, detailed export) — EXACT

| ~phase | role | In+CW | In−CW | Cache Read | Output | Total | Cost |
|--------|------|------:|------:|-----------:|-------:|------:|------|
| 1 | architecture_analyst | 36396 | 18 | 106502 | 3204 | 146120 | Included |
| 2 | security_analyst | 37329 | 21 | 137965 | 3031 | 178346 | Included |
| 3 | test_designer | 15757 | 15 | 39511 | 2775 | 58058 | Included |
| 4 | coordinator | 11060 | 30 | 82884 | 1901 | 95875 | Included |
| **Sum** |  | **100542** | **84** | **366862** | **10911** | **478399** | Included |

Exact match vs harness service_total **478399**. sdk_total 945803 audit-only.

- **STOP:** D not started. Do not auto-retry.

## D-rep1 (real-case-01 / D / experimental_repetition=1) — COUNTED

- Baseline: `experiment-baseline-v1.4` / checkpoint `v1.4.1`
- Run id: `20260821T162233Z-real-case-01-D-luna-r1-460604c6`
- Condition: D (multi + history)
- `model_params`: pinned 1m/medium/false
- Outcome: **valid_success** (V fail×2, F pass×2)
- Test: `test_ec_ssh_hmac_rejection.py`
- service_total **474882**; sdk_total 939965; accounting valid; stop=false
- ≈US$ lista 0.056877
- Artifacts preserved under `results/raw/20260821T162233Z-real-case-01-D-luna-r1-460604c6/` (dir sha256 `fcd96583004733f8b75fe4f2ef8736e9b66e280e5bbaba318db182d9c677f322`)
- A–D summary: `docs/REAL_CASE_01_A_D_SUMMARY.md`
### Panel reconcile (researcher, detailed export) — EXACT

| ~phase | role | In+CW | In−CW | Cache Read | Output | Total | Cost |
|--------|------|------:|------:|-----------:|-------:|------:|------|
| 1 | architecture_analyst | 67749 | 15 | 74360 | 2533 | 144657 | Included |
| 2 | security_analyst | 58302 | 15 | 102512 | 3243 | 164072 | Included |
| 3 | test_designer | 20008 | 18 | 56972 | 2480 | 79478 | Included |
| 4 | coordinator | 10003 | 30 | 75177 | 1465 | 86675 | Included |
| **Sum** |  | **156062** | **78** | **309021** | **9721** | **474882** | Included |

Exact match vs harness service_total **474882**. sdk_total 939965 audit-only.

Pool UI (researcher): `gpt-5.6-luna-medium` · **3.3M** tokens · **0.5%**.

- **STOP:** real-case-02 not started. Do not auto-retry D.

## real-case-01-complete-v1.0

- Tag: `real-case-01-complete-v1.0` → `2e9fe89`
- Units: 4/4 valid; success 3; valid_failure 1; panel_reconciliation complete; protocol_deviations 0
- Pool UI at close: ~0.5% / 3.3M tokens shown

## real-case-02 / B-rep1 — COUNTED

- Run: `20260821T163348Z-real-case-02-B-luna-r1-21950837`
- Order slot: first of B→C→D→A
- Outcome: **valid_success** (V fail×2, F pass×2)
- Test: `test_svg_xlink_javascript.py`
- service_total **809796**; sdk 1612803; accounting valid; stop=false
- `model_params` pinned; package hash `bb261202…` verified
- result_dir sha256 `2decc23d06423bc0e00e91a11da89e606a485b9e01eeec5681ee2a06da4aab1b`
- **STOP:** C not started. Await panel reconcile.

## ops-panel-policy-001

- Operational amendment only (not experimental): after real-case-01 A–D exact panel↔harness match on 16 phases, adopt harness as scientific token source per job
- Panel: pool snapshot before/after each case; case-end reconcile; immediate reconcile only on anomaly
- Doc: `docs/PANEL_RECONCILE_POLICY.md`
- model_calls: 0
- real-case-02 B already counted under harness; detailed panel for B deferred to case-02 close unless anomaly

## real-case-02 / C-rep1 — COUNTED

- Run: `20260821T165718Z-real-case-02-C-luna-r1-5399097d` @ `fd988e3`
- Outcome: **valid_failure** (`generated_test_fails_fixed_revision`) — V fail×2, F fail×2
- Test: `test_svg_animation_security.py`
- service_total **587570**; stop=false; accounting valid; no anomaly
- analysis_inclusion=true
- **STOP:** D not started. Panel deferred to case-02 close.

## ops-batch-execution-001

- Operational amendment: sequential case batch with automatic advance on valid_success/valid_failure; stop only on anomaly gates
- CLI: `batch-plan` / `batch-run`; modules `batch_gates`, `batch_supervisor`
- Docs: `docs/BATCH_EXECUTION_POLICY.md`
- Tests: simulated D→A advance and stop-on-token_stop without retry
- model_calls: 0 at amendment commit
- Does not change A–D design, prompts, model, or statistics

## real-case-02 batch D→A — COMPLETE

- Tool: `tcc-pilot batch-run --case real-case-02 --from-condition D --confirm-spend` @ `88792a6`
- D: `20260821T170757Z-real-case-02-D-luna-r1-ed9b4422` · valid_success · service 481272 · advance
- A: `20260821T171231Z-real-case-02-A-luna-r1-0432a964` · valid_success · service 626726 · advance
- Case units B–C–D–A: 4/4 included; deviations 0; Σ service **2505364**
- Summary: `docs/REAL_CASE_02_B_C_D_A_SUMMARY.md`
- **stop_reason=`case_completed`** — do not start real-case-03
- Panel/pool snapshot: pending researcher close

## ops-batch-supervisor-freeze-v1.0

- Tag: `pilot-batch-supervisor-v1.0` @ `5d6fa67` (pushed)
- Adds: skip already-completed units (default); `case_completed` stop reason; `--force-rerun`
- Tests: simulated advance, stop-without-retry, skip-completed (no Luna)
- Doc: `docs/BATCH_SUPERVISOR_CHECKPOINT_v1.0.md`
- model_calls: 0 at freeze commit
- Note: Luna spend for D→A already occurred under `88792a6`; freeze does not re-run

## real-case-02 panel close — COMPLETE (v1.1)

- Σ Luna panel / harness: **2505364** — 16/16 Exact; Included; gpt-5.6-luna-medium; Max Mode=No; auto ignored
- Pool snapshot: 2026-08-21 14:43 -03 · **0.9%** · residual ~**US$ 19.82** · Tokens UI **5.8M**
- `real-case-02-complete-v1.0` @ `f1c8e55`: prematura; preservada; superseded_by v1.1
- Tag: `real-case-02-complete-v1.1`
- **STOP:** real-case-03 blocked until explicit GO

## real-case-03 batch C→D→A→B — COMPLETE

- GO explícito; preflight OK; `tcc-pilot batch-run --case real-case-03 --confirm-spend` @ `e4e68c3`
- C/D/A/B: all **valid_failure** · Σ service **2857543** · `case_completed`
- Panel: 16/16 Exact · Included · gpt-5.6-luna-medium · Max Mode=No · auto ignored
- Pool end: **1.3%** · ~US$ **19.74** · Tokens UI **8.6M** (start was 0.9%/5.8M)
- Tag: `real-case-03-complete-v1.0`
- Methodological sample: **12/12** scientific units
- **STOP:** no further cases without explicit GO

## methodological-experiment-complete-v1.0

- Offline consolidation (no Luna): CSV/JSON 12 units, figures, failure taxonomy F1–F6
- Docs: `METHODOLOGICAL_EXPERIMENT_SUMMARY.md`, `FAILURE_TAXONOMY_METHODOLOGICAL.md`, `ADVISOR_BRIEFING_METHODOLOGICAL_PILOT.md`
- Totals: 6/12 success · 7 779 967 service tokens · case effect PyJWT/Bleach 75% vs WebOb 0%
- Tag: `methodological-experiment-complete-v1.0`
- **STOP:** next GO = advisor/analysis only — no new spend

## main experiment — Luna segment COMPLETE (360/360)

- Baseline: `main-experiment-baseline-v1.0` · freeze científico GO
- Queue: `main-run --confirm-spend` then `--continue-luna-only` (cases 02–30)
- Official units: **360/360** advance · **62** valid_success · **298** valid_failure · **0** protocol deviations in official set
- Σ `service_total` (official): **260 499 352**
- Panel CSV (30–31 Aug): 1454 Luna rows · Included · Max Mode=No · `gpt-5.6-luna-medium` · panel Total (w/ cache) 264 795 638 · **UI 4.6% / 264.8M**
- Ops notes: Waitress oracle commit sync; aiohttp symlink extract skip; one `token_stop` re-run; 2 orphan `running` dirs ignored
- Docs: `docs/MAIN_LUNA_SEGMENT_SUMMARY.md`, `docs/data/main_luna_units.{json,csv}`, `docs/data/main_luna_aggregates.json`
- **STOP:** Terra (360) and Sol (60) require explicit GO — not started

## main experiment — Terra segment COMPLETE (360/360)

- Watchdog: `terra_segment_completed` em 2026-09-14T13:29:44-03
- Official advance: **360/360** · **102** valid_success · **257** valid_failure · **1** no_test_generated
- Protocolo completo (quatro fases finished): **356/360** · os 102 sucessos estão nesse subconjunto
- Fora do conjunto confirmatório: `main-case-07-D-r3`, `15-B-r1`, `16-D-r1`, `19-C-r3` (uma fase com status error)
- Σ `service_total` oficial: **191 031 649** · confirmatório: **188 622 939**
- Docs: `docs/MAIN_TERRA_SEGMENT_SUMMARY.md`, `docs/data/main_terra_units.{json,csv}`, `docs/data/main_terra_aggregates.json`

## main experiment — Sol original COMPLETE + Ext1 COMPLETE; Ext2 não executada

- Sol original: `sol_segment_completed` em 2026-09-21T02:13:50-03 · 60/60 advance
- Ext1: `sol_extension_ext1_completed` em 2026-09-21T07:39:52-03 · 60/60 advance · cohort `extension`
- Ext2: não iniciada
- Protocolo completo: **22/120** · sucessos entre eles: **0**
- Incompletos técnicos: **98** (73 sem teste, 25 com teste e fase em erro) · relatórios de fase em erro não vazios: **0**
- Σ `service_total` oficial 120: **25 958 609** (original 11 829 073 + Ext1 14 129 536)
- Decisão: `docs/SOL_DISPOSITION.md` — confirmatório = Luna × Terra; Sol não entra como terceiro braço
- RCA: `docs/SOL_FAILURE_RCA.md` — `status=error` vindo de `result.status`, sem usage e sem texto final; aceito pelo serviço (`sdk_run_id` em 207/208); mesmo modo em Terra 4/1440 e Luna 0/1440
- Contabilidade (leitura desta entrada, corrigida na seção seguinte): 208 fases sem usage ⇒ 25 958 609 tratado então como **piso**
- Docs: `docs/MAIN_SOL_SEGMENT_SUMMARY.md`, `docs/MAIN_LUNA_TERRA_COMPARISON.md`, `docs/data/main_sol_units.{json,csv}`
- **STOP:** não reexecutar os 98; não abrir Ext2 sem checkpoint novo de cota e decisão explícita

## RCA do Sol — causa confirmada por reprodução (2026-09-21)

- Instrumentação: `TCC_PHASE_DIAGNOSTICS=1` (opt-in) grava stream + `RunResult` + `Run`; `SDKStatusMessage` com `status=ERROR` passa a ir para `phase.error_message` (`error_type=SDKStatusError`). Caminho oficial inalterado; nenhum `record.json` oficial reescrito.
- Imagens: `scripts/rebuild_case_images.sh main-case-23` reconstruiu V/F a partir de `artifacts/main-case-23-audit/{v,f}`. Digests ≠ freeze; oráculo revalidado V=1 / F=0.
- Diagnóstico (fora de `results/main`): `main-case-23/A/r1` → `error|finished|error|error` · `r2` → `finished|finished|error|error` · 5/8 fases bloqueadas · fases 3 e 4 bloqueadas nas duas.
- **Causa:** provedor recusa antes do modelo — *"Unable to reach the model provider OpenAI flagged this request for potential high-risk cybersecurity activity"*. Mensagem existe só no stream; `RunResult` não tem campo de erro (daí `error_message` vazio nos 207 oficiais).
- Gradiente por papel (480 fases oficiais): `implementer` 82% · `test_designer` 47% · `explorer` 45% · `security_analyst` 14%. Condição experimental não discrimina (41–48%). Luna 1440/1440 aceitas ⇒ bloqueio é da rota do `gpt-5.6-sol`.
- Contabilidade revista: fases bloqueadas não chegam ao modelo ⇒ consumo esperado nulo no provedor; 25 958 609 é o total do harness, não necessariamente o custo real. Export de painel segue como fonte definitiva.
- Custo do diagnóstico: 76 507 + 219 585 tokens canônicos, fora do contador oficial.
- Docs atualizados: `SOL_FAILURE_RCA.md`, `SOL_DISPOSITION.md`, `resultados.tex`, `discussao.tex`, `conclusao.tex`
- **STOP:** Ext2 segue fechada; não reescrever prompt para contornar a guarda

## Eligibility pilot — Kimi K3 COMPLETE (8/8 attempted, 2026-09-21)

- Pré-registro: `config/eligibility_pilot_v1.0.json` · docs: `docs/ELIGIBILITY_PILOT.md`
- Fila: casos 01 e 23 × A/D × r1/r2 · `kimi-k3` `reasoning=high` (catálogo sem `1m/medium/false`)
- Dir: `results/eligibility-pilot/` · fora do teto 780M · `confirmatory_inclusion=false` · Ext2 fechada
- Protocolo completo: **7/8** · bloqueio cybersecurity: **0** · sucesso V/F: **1/8** (`main-case-01-D-r1`)
- Incompleto: `main-case-23-A-kimi-r1` → `token_stop` na fase 3 (1,90M), não filtro de provedor
- Σ `service_total`: **6 114 324**
- Critério pré-registrado (≥75% completo e 0 bloqueios 3/4): **PASS**
- GLM 5.2: **fora** (decisão: só Kimi K3)
- **STOP:** não misturar com Luna×Terra; não promover Kimi a terceiro braço confirmatório sem nova emenda

## Kimi stratum observational — PRE-REGISTERED + RUNNING (60)

- Pré-registro: `config/kimi_stratum_v1.0.json` · protocolo: `docs/KIMI_STRATUM_PROTOCOL.md`
- Mesmos 5 casos do Sol original (01, 22, 23, 25, 28) × A–D × 3 = **60**
- `kimi-k3` `reasoning=high` · cohort `kimi_stratum` · dir `results/kimi-stratum/`
- Observacional: **não** substitui Sol; **não** entra no GLMM Luna×Terra; Ext2 fechada
- Piloto de elegibilidade permanece separado (8 unidades); células sobrepostas são reexecuções independentes
- Watch: `scripts/watch_kimi_stratum.sh`

## GLM stratum observational — COMPLETE (60/60, 2026-09-22)

- Pré-registro: `config/glm_stratum_v1.0.json` · protocolo: `docs/GLM_STRATUM_PROTOCOL.md`
- Mesmos 5 casos do Sol original (01, 22, 23, 25, 28) × A–D × 3 = **60**
- `glm-5.2` `reasoning=high` · cohort `glm_stratum` · dir `results/glm-stratum/`
- Protocolo completo: **46/60** (77%) · sucesso V/F: **15/60** (25%) · bloqueio cybersecurity: **0**
- Σ `service_total`: **62 536 166**
- Completas por caso: 01: 12/12 · 22: 3/12 · 23: 9/12 · 25: 10/12 · 28: 12/12
- Incompletas (14): predominantemente `cancelled` (caso 22 mais afetado); sem filtro de provedor
- Observacional: **não** substitui Sol; **não** entra no GLMM Luna×Terra; Ext2 fechada
- Watch: `scripts/watch_glm_stratum.sh` → `glm_stratum_completed`

## Grok stratum observational — PRE-REGISTERED + RUNNING (60, 2026-09-28)

- Pré-registro: `config/grok_stratum_v1.0.json` · protocolo: `docs/GROK_STRATUM_PROTOCOL.md`
- Mesmos 5 casos do Sol original (01, 22, 23, 25, 28) × A–D × 3 = **60**
- `grok-4.7` `context=256k` `reasoning_effort=medium` `fast=false` · cohort `grok_stratum` · dir `results/grok-stratum/`
- Catálogo lista 500k, mas a rota rejeita esse contexto. Pin executável: 256k / medium / fast=false. Sem `1m`.
- Duas unidades A/r1 e A/r2 de 28/09 01:45, com o pin 500k rejeitado e 0 tokens, foram descartadas antes da fila válida.
- Execução em três processos simultâneos (`--shards 3`), 20 unidades cada. Fila e pin inalterados.
- Observacional: **não** substitui Sol; **não** entra no GLMM Luna×Terra; Ext2 fechada
- Watch: `scripts/watch_grok_stratum.sh 0 3` (e shards 1 e 2)

## Grok stratum observational — COMPLETE (60/60, 2026-09-28)

- Protocolo completo: **54/60** (90%) · sucesso V/F: **33/60** (55%) · bloqueio cybersecurity: **0**
- Σ `service_total`: **70 800 383**
- Completas por caso: 01: 11/12 · 22: 8/12 · 23: 12/12 · 25: 11/12 · 28: 12/12
- Sucessos por caso: 01: 4 · 22: 1 · 23: 11 · 25: 5 · 28: 12
- Incompletas (6): predominam `cancelled`, quatro no Django (caso 22); uma unidade com teste V/F teve a fase 4 cancelada depois do artefato
- Export `usage-events-2026-09-28`: `grok-4.7-medium` 75 911 318 tokens (245 eventos na janela da fila, 75 902 190; 1 sonda anterior, 9 128). Harness das 60: 70 800 383. `grok-4.7-xhigh` e `grok-bot` ficam fora. Custo no CSV é `Included`, sem percentual de cota.

## wave-spend-20 — leva caso 02 COMPLETE na conta errada (2026-10-12)

- Pré-registro: `config/wave_spend_20_v1.0.json` · log: `logs/wave_spend_20_20261012.log`
- **Erro operacional:** chave da conta **US$ 400** no `.env`; leva inteira debitou essa conta (Other ~3,3%, glm-5.2-high ~2,9% informado pelo painel).
- Grok extend25 `main-case-02`: **12/12** protocolo completo · **12/12** sucesso V/F · Σ **6 140 952** · `results/grok-extend25/`
- GLM extend25 `main-case-02`: **10/10** protocolo completo · **4/10** sucesso V/F · Σ **4 909 160** · `results/glm-extend25/`
- **STOP** na conta US$ 400 para extend25 caso 02 (células já gravadas).
- `.env` trocado para conta **US$ 20** (2026-10-12 tarde); SDK lista 45 modelos OK.
- Próximo GO: snapshot % na conta US$ 20; retomar com `--limit` em `main-case-03+` (runner faz `skip` no caso 02).

## extend25-usd400 — retomada após Docker 04 (2026-10-27)

- Conta: **US$ 400** (`.env`) · imagens Docker: `main-case-04` … `07` via `rebuild_case_images.sh`
- Noite anterior parou em `main-case-04:vulnerable` ausente; GLM da fila não rodou.
- Relançamento: `GROK_LIMIT=18` `GLM_LIMIT=14` · log `logs/overnight_extend25_usd400_20261027T100345.log` · PID fila ~335249
- Retries Grok caso 03: C-r3, A-r3, B-r3 (B-r2 mantido completo); depois fila 04+

## extend25 — falha bridge GLM + correção (2026-10-27 tarde)

- Leva `20261027T100345` terminou 14:32; Grok +18 (caso 04 completo, início 05); GLM +14 em ~10s com `Connection refused` / bridge SDK (0 tokens).
- **Causa provável:** transição Grok→GLM sem pausa; bridge local do Cursor recusou conexão.
- **Correção:** `archive_bridge_failures.py`; runner ignora artefatos bridge 0-token; `--limit` só conta jobs com tokens ou protocolo completo; pausa 90s antes do bloco GLM no script overnight.
- **Arquivado:** 3 Grok (05-A) + 14 GLM em `archived/20261027T150600`.
- **Retry:** `logs/glm_retry_probe_20261027.log` · GLM `--all --limit 3` (probe em `03-C-glm-r1`).
- **Leva caso 03:** GLM `--limit 9` + Grok `--limit 2` · script `run_case03_glm9_grok2.sh` · **03 fechado 12/12** Grok+GLM (2026-10-28).
- **Noite extend25:** `run_overnight_extend25_usd400.sh` · Docker **08–12** + Grok **18** + GLM **14** · log `overnight_extend25_usd400_*.log` mais recente.
- **Leva 2026-10-29 manhã:** Grok **20** + GLM **16** · Docker **13–15** · fim 08:13 → GROK **90**/300 · GLM **65**/300.

## extend25-usd400 — overnight 29→30/10 + cruzamento usage (2026-10-30)

- **Overnight:** `logs/overnight_extend25_usd400_20261029T225639.log` · Grok **22** + GLM **18** · fim **07:01** → cohort **GROK 138/300** (118 ok, 50 V/F) · **GLM 103/300** (85 ok, 8 V/F).
- **Painel** (ciclo 12 out–12 nov): Other **62,3%** · `glm-5.2-high` **193,6M / 61,6%** · Cursor Models **23,6%** · `grok-4.7-medium` **208,5M / 6,4%** · `grok-4.7-xhigh` **290M / 5,9%** (fora do pin SDK).
- **Export:** `usage-events-2026-10-30(1).csv` cruzado com `started_at`/`finished_at` dos `record.json` · doc **`docs/USAGE_CROSSREF_2026-10-30.md`** · CSV **`docs/data/usage_crossref_2026-10-30.csv`** · script **`scripts/crossref_usage_events.py`**.
- **Calibração:** Grok CSV ≈ harness (+5%); GLM CSV > harness (~+65%) — US$/unidade GLM via **Δ% painel por leva**. Composer/xhigh/bots **não** entram no custo protocolo extend25.
- **Alerta operacional:** leva `…153516` (29/10 tarde) teve **~20M tokens xhigh** no horário da fila — separar de `grok-4.7-medium` na redação.

## extend25 — exclusão de painel na vinculação (2026-11-05)

- Linha **fora do protocolo:** `Nov 5, 07:39 PM` · Included · `grok-4.7-medium` · **89.7K**.
- A fila do harness encerrou às **15:01 -03**. Esse lançamento não entra em job nem no total não atribuído.
- Regra em `scripts/crossref_usage_events.py` (`2026-11-05-grok-medium-89.7k`): modelo `grok-4.7-medium`, 89 650–89 749 tokens, janela 19:37–19:41 UTC ou 22:37–22:41 UTC (19:39 -03).
- **Aplicada em 2026-11-11:** 1 evento, **89 735** tokens, `2026-11-05T19:39:01Z`.

## extend25 — cruzamento usage 11 nov 2026

- **Painel** (ciclo 12 out–12 nov): Cursor Models **4,4B / 72%** · `grok-4.7-medium` **486,7M / 14,1%** · `grok-4.7-xhigh` **2,2B / 43,8%** (fora do pin) · Other Models **485,8M / 100%** · `glm-5.2-high` **276,5M / 85,3%**.
- **Export:** `usage-events-2026-11-11(1).csv` · doc **`docs/USAGE_CROSSREF_2026-11-11.md`** · CSV **`docs/data/usage_crossref_2026-11-11.csv`**.
- **Identidade (duas somas):** Grok medium CSV 480 993 720 + 12 out 6 140 952 = 487 134 672 vs painel 486,7M. GLM high CSV 253 324 667 + 12 out 6 171 029 + Free 16 980 566 = 276 476 262 vs painel 276,5M.
- **Harness:** Grok extend25 **300/300** · `service_total` **365 262 692**. GLM extend25 **159/300** · **147 805 122**.
- **Testes novos** (job iniciado após 30 out 14:49 UTC): Grok **162** · harness 199 074 546 · CSV medium 278 576 640. GLM **56** · harness 45 101 723 · CSV high Included 65 890 699.
- xhigh, composer, bots, Qwen (`User API Key`) e a linha de 89 735 ficam fora do pin.

## extend25 — conciliação 12 nov 2026 (saldo US$ 25)

- **Sem export novo.** O CSV de 11 nov termina em **17:28:48 UTC**. As 14 células de GLM posteriores ficam só no harness.
- **Identidade antiga preservada:** Grok **300** / service **365 262 692**. GLM dentro do CSV **159** / **147 805 122**.
- **GLM agora:** **173/300** vinculadas, protocolo **132**, V/F **14**, service **156 272 489**. Próxima célula livre: `main-case-16` A r3. Faltam **127**.
- **Dólar:** `job_tokens` × US$ 0,40/M. Três quedas coladas (23→19→17→14) somam US$ 9; a estimativa dá US$ 9,29. A leva de 12 nov 00:47–01:27 −03 gastou US$ 10,73 estimados em 26 821 063 job tokens. Saldo previsto perto de **US$ 3**, ainda sem colagem.
- Doc **`docs/USAGE_CROSSREF_2026-11-12.md`**. O `service_total` zera em parada no meio da fase e não serve de base para esse saldo.

## extend25 — alinhamento 16 nov 2026

- Leva `logs/glm_extend25_rest_20261116T130114.log` encerrou **16:06 −03** ao passar de US$ 20 estimados (**US$ 20,41**, 51 015 829 job tokens). Sem corte no meio da fase.
- **GLM agora:** **202/300** · protocolo **152** · V/F **21** · service **189 499 817**. Próxima: `main-case-18` A r2. Faltam **98**. Grok segue **300 / 224 / 100**.
- **Export tarde** `usage-events-2026-11-16.csv`: `glm-5.2-high` **57 763 499** (29 janelas); stack `composer-2.5` **1 615 074**. **Export manhã** `(1)`: pin Composer = só **`composer-2.5-fast` 570 102 228** nas janelas **05:13–11:19 UTC** (não somar `composer-2.5` pré-fila 874k nem linha residual 499k). GLM 8 células **03:47–04:27 UTC** sem `glm-5.2-high` Included neste recorte. Doc **`docs/USAGE_CROSSREF_2026-11-16.md`**.

## composer-all30 — 5 filas (2026-11-12)

- Pré-registro: `config/composer_all30_v1.0.json` · pin `composer-2.5` `fast=true` (default do catálogo) · cohort `composer_all30` · dir `results/composer-all30`
- 30 casos × A–D × 3 = **360**, fatiados em **5 filas disjuntas** de 72. Não entra em `results/main` nem no GLMM Luna×Terra.
- Prazo para não abrir célula nova: **2026-11-12T10:20:00-03:00**. Watch: `scripts/watch_composer_all30.sh` · logs `logs/composer_all30_shard*of5_20261112T021349.log`
- Fase 1 da primeira célula (`main-case-01` A r1) fechou em 47s, sem rejeição de parâmetro.
