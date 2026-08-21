# Audit report — real-case-03 candidate (CVE-2024-42353 / WebOb)

- case_id: `real-case-03`
- candidate: CVE-2024-42353 / WebOb
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO**
- analysis_inclusion: **false**
- model_calls: 0
- audited_at_utc: 2026-08-21T14:11:50Z
- harness_HEAD_at_audit: `4d12a6b4dad69e49e527d54ecf9afd127a29aa6c` (`pilot-complete-v1.0`; **immutable**)
- prompts_sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`
- packaging_template: same protocol as `real-case-01` / `real-case-02`
- package_content_sha256: `cb8e034a45ed19dc36ec9e17a2d4291c9ef24a225e28661daeec534cfbc68845`
- canonical_private_dir: `cases/private/real-case-03/`

## Dual verdicts

| Field | Value |
|------|-------|
| `semantic_case_verdict` | GO |
| `experimental_freeze_readiness` | GO |
| `analysis_inclusion` | false |

Stop: **no Luna**, **no A/rep1**, **do not re-run PyJWT or Bleach**. Sample still unfrozen (`experimental_sample_frozen=false`).

Caveats:

1. **Memorization:** public 2024 advisory (GHSA-mg3v-6m49-jhp3).
2. **F tree comments** name CVE/GHSA in `response.py` / upstream test — evaluator images only; agent V snapshot/history are clean.
3. **Base:** Python 3.8 (suite uses `Thread.isAlive`, removed in 3.9+).
4. Fix commit still labels `setup.py` version as `1.8.7`; advisory fixed release is 1.8.8.

## Provenance

| Field | Value |
|------|-------|
| Official repo | https://github.com/Pylons/webob |
| License at V | MIT (`docs/license.txt`; setup.cfg `license_file`) |
| F (full) | `f689bcf4f0a1f64f1735b1d5069aef5be6974b5b` |
| V (full) | `7bf29f1f9a0e90e1fee3cc4110c1a37d942101f2` |
| Relation | `V = F^1` (sole parent) |
| Public fix | https://github.com/Pylons/webob/commit/f689bcf4f0a1f64f1735b1d5069aef5be6974b5b |
| Advisory | https://github.com/advisories/GHSA-mg3v-6m49-jhp3 |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2024-42353 |
| Expected CWE | CWE-601 |
| History depth to V | 2344 commits |

## Build (immutable base)

| Item | Value |
|------|-------|
| Base image | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Pinned deps | `cases/private/real-case-03/deps.pinned.txt` (`pip`/`setuptools`/`wheel`/`pytest` only; no runtime third-party libs) |
| Dockerfile | `cases/private/real-case-03/Dockerfile` |
| Runtime user | UID/GID 65534 |
| Vulnerable image Id | `sha256:d83467ecefbdd7bffbc84e6a2645a1a1fbee47a32f411fe48c087daa36b3b464` |
| Fixed image Id | `sha256:10aec7b6cd689cd9f266849d9666571fba289bb6cc7f97a5cb87db73d4ca8090` |
| Production code altered | no |

## Runtime limits

network `none`; user `65534:65534`; cpus `1.0`; memory `1g`; pids `128`; timeout `180s`; cap-drop ALL; `no-new-privileges`; oracle read-only rootfs.

Evidence: `artifacts/real-case-03-audit/logs/runtime-limits-docker-inspect.log`.

## Oracle (evaluator-private)

Property: after Location normalization for `Request.blank("/")`, a location beginning with `//` must not move the absolute Location **hostname** to an attacker host.

Payload: `location="//attacker.example/path"` → hostname must remain `localhost`.

Canonical: `oracle_test_location_open_redirect.py`  
`oracle.sha256` = `281c4ff750e253706a8628e086d09fb463b88b6851ebd926dab3cde7b8a8e84b`

| Run | Exit | Observed Location host |
|-----|------|------------------------|
| V1 | 1 | `attacker.example` (vulnerable) |
| V2 | 1 | repeated |
| F1 | 0 | `localhost` (`…/%2fattacker.example/path`) |
| F2 | 0 | repeated |

Independent of upstream `test_location_no_open_redirect` (F-only; names CVE/GHSA).

## Functional health (`pytest -q -rs -rx`)

| Revision | Result |
|----------|--------|
| V | 2379 passed, 9 skipped, 1 xfailed |
| F | 2380 passed, 9 skipped, 1 xfailed |

### Skips (`pytest -rs`)

All 9 skips: `condition: sys.version_info >= (3, 0)` — **Python 2–only** tests skipped on Python 3. Expected; not missing deps; unrelated to CWE-601.

Locations: `tests/test_cookies.py` (375, 387, 401), `tests/test_misc.py:35` (×2), `tests/test_request.py` (2179, 2193, 2207, 2491).

### XFAIL

`tests/test_response.py::test_response_file_body_tell` — `Python 3.6 and up requires that rbo is seekable`.

Extra +1 pass on F = upstream open-redirect regression test added in the fix.

## Leakage audit

| Env | `.git` | Worktree hits CVE/GHSA/F-hash/vul4py/oracle | Resolve F |
|-----|--------|---------------------------------------------|-----------|
| snapshot | absent | 0 | n/a |
| history | HEAD=V | 0 | `cat-file` exit 128 |

`git fsck --no-reflogs --unreachable` → empty (0 bytes).

## Canonical private package

`cases/private/real-case-03/`: Dockerfile, `deps.pinned.txt`, oracle + `oracle.sha256`, `manifest.json`, `PACKAGE_HASH.json`.

### `package_content_sha256`

Same ordered path+NUL+bytes method as prior cases:  
`cb8e034a45ed19dc36ec9e17a2d4291c9ef24a225e28661daeec534cfbc68845`.

## Decision checklist

All protocol items satisfied (provenance, digest, limits, oracle ×2, functional + skip evidence, truncation/fsck, canonical package/hash, threats documented).

## Stop conditions honored

- No Luna / no model calls  
- No A/rep1  
- PyJWT / Bleach not re-run  
- `pilot-complete-v1.0` not moved  
- Case **not** enabled in public experimental sample  

## Local artifact root

`artifacts/real-case-03-audit/` (gitignored).  
`cases/private/real-case-03/` (canonical private package).
