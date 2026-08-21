# Audit report — real-case-01 candidate (CVE-2022-29217 / PyJWT)

- case_id: `real-case-01`
- candidate: CVE-2022-29217 / PyJWT
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO**
- analysis_inclusion: **false**
- model_calls: 0
- audited_at_utc: 2026-08-21T13:45:00Z
- reeval_at_utc: 2026-08-21T13:51:14Z
- harness_HEAD_at_reeval: `c68ed2ea7c5a9af689071e6e75de830016c75f7a`
- prompts_sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`
- evaluator: `tcc_pilot.evaluator`
- cursor_sdk: 1.0.28
- docker: 29.5.0
- package_content_sha256: `5903b5b950705fc38af80ede7ae7345e2867cc799bac4f776259960f680ed265`
- canonical_private_dir: `cases/private/real-case-01/`

## Dual verdicts

| Field | Value | Meaning |
|------|-------|---------|
| `semantic_case_verdict` | GO | V vs F is distinguishable by the private behavioral oracle under controlled packaging |
| `experimental_freeze_readiness` | GO | Protocol evidence gaps from reaudit are closed (limits, digest, skip, fsck, canonical private copies, package hash) |
| `analysis_inclusion` | false | Not in article sample; no A/rep1; sample freeze still pending |

The case passed semantically and is now freeze-ready at the **package** level. It is still correct to stop here: **no Luna** and **no A/rep1**. Inclusion in the experimental sample still requires freezing the full sample + `experiment-baseline-v1.0` and explicit approval.

Caveats that travel with the case (do not reopen freeze readiness):

1. **Memorization threat:** public 2022 advisory; must not be the only real case in the article.
2. **Not sample-frozen yet:** package GO ≠ experimental authorization.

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

## Build (immutable base)

| Item | Value |
|------|-------|
| Base image | `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707` |
| Python in-image | 3.10.21 |
| Pinned deps | `cases/private/real-case-01/deps.pinned.txt` (`cryptography==41.0.7`, `pytest==8.3.3`, pip/setuptools/wheel) |
| Dockerfile | `cases/private/real-case-01/Dockerfile` (copied into image contexts at rebuild) |
| Runtime user | UID/GID 65534 |
| Vulnerable image Id | `sha256:439fec65e8e8150c8d345fc359d459c0a1a156cb0a5633ba248c52997c06d8a7` |
| Fixed image Id | `sha256:fd962257d31a33da46c327ecf8b535c0f02ecb4cfe3d6b07327fdb80240f1502` |
| Production code altered | no (infra Dockerfile only) |

## Runtime limits (applied on reeval)

Oracle and functional reeval used:

| Limit | Value | Evidence |
|------|-------|----------|
| network | `none` | `docker inspect` NetworkMode=none |
| user | `65534:65534` | inspect User=65534:65534 |
| cpus | `1.0` | NanoCpus=1000000000 |
| memory | `1g` | Memory=1073741824 |
| pids | `128` | PidsLimit=128 |
| timeout | `180s` | host `timeout 180` wrapping `docker run` |
| caps | drop ALL | CapDrop=[ALL] |
| privileges | `no-new-privileges` | SecurityOpt |
| rootfs (oracle) | read-only + tmpfs `/tmp` | ReadonlyRootfs=true |

Log: `artifacts/real-case-01-audit/logs/runtime-limits-docker-inspect.log`.

## Oracle (evaluator-private)

Behavioral property: asymmetric public-key material must not be accepted as an HMAC secret when decoding HS256 tokens.

- Canonical source + hash: `cases/private/real-case-01/oracle_test_asymmetric_key_not_hmac_secret.py` / `oracle.sha256` = `8964a50ba3d2396607230c45a90ff08b550fe4dcf55fbc27e3e51c848ef09a04`
- Does not read version/commit/diff/source for the verdict.
- Does not use network or timing thresholds.
- Independent of Vul4Py and of upstream `tests/test_advisory.py`.

Harness convention:

- “V fails” = oracle `exit_code != 0`
- “F passes” = oracle `exit_code == 0`

| Run | Exit | Result |
|-----|------|--------|
| V1 | 1 | vulnerable behavior shown |
| V2 | 1 | repeated |
| F1 | 0 | fixed behavior shown |
| F2 | 0 | repeated |

## Functional health (reeval with `-rs`)

Command: `pytest tests/ -q --ignore=tests/test_advisory.py -rs` under the same CPU/memory/PID/network/user limits and 180s timeout.

| Revision | Result |
|----------|--------|
| V | 216 passed, 1 skipped, 1 xfailed |
| F | 216 passed, 1 skipped, 1 xfailed |

### Exact skip (must not be hand-waved)

| Field | Value |
|------|-------|
| nodeid | `tests/test_api_jws.py::TestJWS::test_missing_crypto_library_better_error_messages` |
| pytest `-rs` reason | `Requires cryptography library not installed` |
| decorator | `@no_crypto_required` (runs only when cryptography is **absent**) |
| interpretation | Skip is **expected and acceptable**: cryptography **is** installed (`jwt.algorithms.has_crypto` True). This is a negative-path test for missing-crypto error messaging, not a missing dependency for the CVE property. RSA/ECDSA tests that require crypto **passed**. |

Log: `artifacts/real-case-01-audit/logs/functional-*-rs-reeval.log`, detail in `functional-V-jws-skip-detail.log`.

## Leakage audit (agent-visible envs)

| Env | `.git` | Worktree hits for CVE/GHSA/Vul4Py/F-hash/`test_advisory` | Git resolve F |
|-----|--------|----------------------------------------------------------|---------------|
| snapshot (archive of V) | absent | 0 | n/a |
| history (truncated at V) | present, HEAD=V | 0 | fail (`cat-file` exit 128) |

Additional truncation evidence:

```text
git fsck --no-reflogs --unreachable
# empty output (0 bytes); no unreachable/dangling markers for F
```

Log: `artifacts/real-case-01-audit/logs/git-fsck-unreachable-only.log`. Remotes/tags empty on history env. Private oracle not present in agent envs.

## Canonical private package

Persisted under `cases/private/real-case-01/` (trackable; only `cases/private/oracles.json` remains gitignored for evaluator secrets registry):

| File | Role |
|------|------|
| `Dockerfile` | immutable-base build |
| `deps.pinned.txt` | pip pins |
| `oracle_test_asymmetric_key_not_hmac_secret.py` | private oracle source |
| `oracle.sha256` | oracle content hash |
| `manifest.json` | private case manifest |
| `PACKAGE_HASH.json` | hash method + ordered membership |

Operational mirrors, bulky logs, and docker image layers remain under gitignored `artifacts/real-case-01-audit/`.

### `package_content_sha256` method

Documented in `PACKAGE_HASH.json`:

1. Ordered paths: `Dockerfile`, `deps.pinned.txt`, `oracle_test_asymmetric_key_not_hmac_secret.py`, `oracle.sha256`, then `manifest.json` with keys `package_content_sha256` / `package_hash_spec` removed, serialized with `sort_keys=True`, `separators=(',', ':')`, trailing newline.
2. For each `(path, bytes)`: `SHA256.update(path UTF-8); update(NUL); update(bytes); update(NUL)`.
3. Digest hex = `5903b5b950705fc38af80ede7ae7345e2867cc799bac4f776259960f680ed265`.

## Decision checklist

- Provenance / V=F^1: satisfied
- Immutable base digest: satisfied
- Resource limits (CPU, memory, PIDs, timeout, network, UID): satisfied and evidenced
- Functional health + exact crypto skip nodeid/reason: satisfied
- Behavioral oracle V×2 fail / F×2 pass under limits: satisfied
- Snapshot/history isolation + `git fsck --no-reflogs --unreachable`: satisfied
- Canonical private copies + documented package hash: satisfied
- Memorization risk documented: satisfied

## Stop conditions honored

- No Luna / no model calls
- No A/rep1
- Prompts unchanged
- Case **not** auto-added to experimental sample
- Freeze/tag of full sample deferred until explicit approval

## Local artifact root

`artifacts/real-case-01-audit/` (gitignored operational tree).
`cases/private/real-case-01/` (canonical private package; persistent).
