# Audit report — real-case-01 candidate (CVE-2022-29217 / PyJWT)

- case_id: `real-case-01`
- candidate: CVE-2022-29217 / PyJWT
- status_after_audit: **GO** (packaging model validated; **not** yet frozen into experimental sample)
- model_calls: 0
- analysis_inclusion: false
- audited_at_utc: 2026-08-21T13:45:00Z
- harness_HEAD: `1bb9b4f6e7cd4d4136b0815f7541fa30335ab78f`
- prompts_sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`
- evaluator: `tcc_pilot.evaluator` (harness above)
- cursor_sdk: 1.0.28
- docker: 29.5.0
- package_content_sha256: `a0bdea9faad53dc55adbe8f1a82bab37610d89b4f43c26d9fb20fa35935d779a`

## Verdict

**GO** — all mandatory criteria in the audit protocol were satisfied in this offline audit.

Caveats (do not block GO, must travel with the case):

1. **Memorization threat:** public 2022 advisory; document in threats_to_validity; case must not be the only real case in the article.
2. **Not sample-frozen yet:** GO authorizes packaging quality only. Inclusion in the experimental sample still requires later freeze of the full sample + `experiment-baseline-v1.0` and explicit approval.
3. Functional suite reports 1 skipped test claiming cryptography missing even though `jwt.algorithms.has_crypto is True` in-image; 216 passed on V and F with `--ignore=tests/test_advisory.py`.

## Provenance

| Field | Value |
|------|-------|
| Official repo | https://github.com/jpadilla/pyjwt |
| License at V | MIT (`LICENSE`) |
| F (full) | `9c528670c455b8d948aff95ed50e22940d1ad3fc` |
| V (full) | `24b29adfebcb4f057a3cef5aaf35653bc0c1c8cc` |
| Relation | `V = F^1` (sole parent); `merge-base --is-ancestor` OK |
| Public fix link | https://github.com/jpadilla/pyjwt/commit/9c528670c455b8d948aff95ed50e22940d1ad3fc |
| Advisory | https://github.com/jpadilla/pyjwt/security/advisories/GHSA-ffqj-6fqr-9h24 |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2022-29217 |
| Versions | V package `2.3.0`; F package `2.4.0` |
| History depth to V | 713 commits |

## Build

| Item | Value |
|------|-------|
| Base image | `python:3.10-slim-bookworm` |
| Python in-image | 3.10.21 |
| Pinned deps | `cryptography==41.0.7`, `pytest==8.3.3`, pip/setuptools/wheel pinned in Dockerfile |
| Runtime user | UID/GID 65534 |
| Network at validate | `none` |
| Vulnerable image Id | `sha256:0b5e6e3cd381c90f193ec1f416209c9e6ee3bca0d3e6a444c8159346ba0c5889` |
| Fixed image Id | `sha256:3aeed3ac4af055b75d5b8e574d4a80ba7fdee51e1b734e6aff13a5975e4d79f6` |
| Production code altered | no (infra Dockerfile only) |

## Oracle (evaluator-private)

Behavioral property: asymmetric public-key material must not be accepted as an HMAC secret when decoding HS256 tokens.

- Does not read version/commit/diff/source for the verdict.
- Does not use network or timing thresholds.
- Does not modify production files.
- Independent of Vul4Py scripts and of upstream `tests/test_advisory.py` (which exists only on F and must remain invisible to agents).

Harness convention mapping:

- “V fails” = security oracle `exit_code != 0` (assertion that rejection occurs fails because V accepts the key)
- “F passes” = security oracle `exit_code == 0`

| Run | Exit | Result |
|-----|------|--------|
| V1 | 1 | vulnerable behavior shown |
| V2 | 1 | repeated |
| F1 | 0 | fixed behavior shown |
| F2 | 0 | repeated |

## Functional health

| Revision | Command | Result |
|----------|---------|--------|
| V | `pytest tests/ -q --ignore=tests/test_advisory.py` | 216 passed, 1 skipped, 1 xfailed |
| F | same | 216 passed, 1 skipped, 1 xfailed |
| F advisory only (private check) | `pytest tests/test_advisory.py -q` | 1 passed |

## Leakage audit (agent-visible envs)

| Env | `.git` | Worktree hits for CVE/GHSA/Vul4Py/F-hash/`test_advisory` | Git resolve F |
|-----|--------|----------------------------------------------------------|---------------|
| snapshot (archive of V) | absent | 0 | n/a |
| history (truncated at V) | present, HEAD=V | 0 | fail (`cat-file` exit 128) |

Remotes/tags empty on history env. Private oracle file not present in agent envs.

## Decision checklist

All GO items marked satisfied: provenance, V/F parent relation, reproducible builds, no production edits, functional health, behavioral oracle, V×2 fail / F×2 pass, deterministic, no network/runtime privilege issues, snapshot/history isolation, images identified, memorization risk documented.

## Stop conditions honored

- No Luna / no model calls
- No A/rep1
- Prompts unchanged
- Case **not** auto-added to experimental sample
- Freeze/tag deferred until explicit approval after review

## Local artifact root

`artifacts/real-case-01-audit/` (gitignored operational tree: mirror, images, logs, private oracle, agent env fixtures).
