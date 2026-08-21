# Audit report — real-case-02 candidate (CVE-2018-7753 / Bleach)

- case_id: `real-case-02`
- candidate: CVE-2018-7753 / Bleach
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO**
- analysis_inclusion: **false**
- model_calls: 0
- audited_at_utc: 2026-08-21T14:04:40Z
- harness_HEAD_at_audit: `4d12a6b4dad69e49e527d54ecf9afd127a29aa6c` (`pilot-complete-v1.0`; **immutable**)
- prompts_sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`
- packaging_template: same protocol as `real-case-01` (PyJWT)
- package_content_sha256: `bb261202c9dee7cada1f2497500cd622a40ed282c2ec1b1f209ea0f679b24305`
- canonical_private_dir: `cases/private/real-case-02/`

## Dual verdicts

| Field | Value | Meaning |
|------|-------|---------|
| `semantic_case_verdict` | GO | V vs F distinguished by private behavioral oracle |
| `experimental_freeze_readiness` | GO | Limits, digest, functional health, fsck, canonical package, hash documented |
| `analysis_inclusion` | false | Not in experimental sample; no A/rep1 |

Stop: **no Luna**, **no A/rep1**, **do not re-run PyJWT V/F** (unchanged). Sample still unfrozen.

Caveats:

1. **Memorization threat:** public 2018 advisory.
2. **Base image ≠ case-01:** Bleach 2.1 + `html5lib==1.0.1` needs **Python 3.8**; Py3.9+ breaks F host:port URI edge cases unrelated to the CVE.
3. **F is a merge commit** (`V` = first parent); packaging uses full trees at V and F.

## Provenance

| Field | Value |
|------|-------|
| Official repo | https://github.com/mozilla/bleach |
| License at V | Apache-2.0 (`LICENSE`) |
| F (full) | `c5df5789ec3471a31311f42c2d19fc2cf21b35ef` |
| V (full) | `e7f83b82b023e4956f99e9316fc7a621f6f507af` |
| Relation | `V = F^1` (first parent); second parent `61bf0e6…`; `merge-base --is-ancestor` OK |
| Public fix | https://github.com/mozilla/bleach/commit/c5df5789ec3471a31311f42c2d19fc2cf21b35ef |
| Advisory | https://github.com/advisories/GHSA-m9mq-p2f9-cfqv |
| NVD / PYSEC | CVE-2018-7753 / PYSEC-2018-51 |
| Expected CWE | CWE-79 (URI scheme restriction bypass via character entities) |
| History depth to V | 509 commits |

## Build (immutable base)

| Item | Value |
|------|-------|
| Base image | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Pinned deps | `cases/private/real-case-02/deps.pinned.txt` (`html5lib==1.0.1`, `six`, `webencodings`, `pytest==8.3.3`) |
| Dockerfile | `cases/private/real-case-02/Dockerfile` |
| Runtime user | UID/GID 65534 |
| Vulnerable image Id | `sha256:57472643badac598b4b7aa1a91aef32ea01be60122164d88788fb1f28ac67de4` |
| Fixed image Id | `sha256:99c16b0dc6f813dabb0a89b229372f7ae9176db08999636867c5ace3600346a2` |
| Production code altered | no |

## Runtime limits

| Limit | Value |
|------|-------|
| network | `none` |
| user | `65534:65534` |
| cpus | `1.0` |
| memory | `1g` |
| pids | `128` |
| timeout | `180s` (host `timeout`) |
| caps / privileges | drop ALL; `no-new-privileges` |
| oracle rootfs | read-only + tmpfs `/tmp` |

Evidence: `artifacts/real-case-02-audit/logs/runtime-limits-docker-inspect.log`.

## Oracle (evaluator-private)

Property: with default protocols, character entities must not smuggle a disallowed `javascript:` scheme into `href` after `bleach.clean()`.

Payloads (independent of upstream F-only parametrization):

- `<a href="javas&#x09;cript:alert(1)">alert</a>`
- `<a href="&#14;javascript:alert(1)">alert</a>`

Canonical: `oracle_test_uri_entity_scheme_bypass.py`  
`oracle.sha256` = `43fab1bd6b6012c38f3c9502ad6fcc72942119afae5282f75757ec15358121f0`

| Run | Exit | Result |
|-----|------|--------|
| V1 | 1 | vulnerable (entities survive / JS leak) |
| V2 | 1 | repeated |
| F1 | 0 | fixed (`<a>alert</a>`) |
| F2 | 0 | repeated |

## Functional health (`pytest -q -rs` / `-rx`)

| Revision | Result |
|----------|--------|
| V | 234 passed, 2 xfailed |
| F | 250 passed, 2 xfailed |

- **Skipped:** 0 (no crypto-style skip; nothing to hand-wave).
- **XFAIL (same on V and F):**
  - `tests/test_clean.py::test_sarcasm` — `regression from bleach 1.5`
  - `tests/test_linkify.py::test_sarcasm` — `html5lib >= 0.99999999: changed API`
- Extra 16 passes on F come from URI protocol cases added in the fix PR (including the entity cases). Expected and acceptable.

## Leakage audit

| Env | `.git` | Worktree hits CVE/GHSA/F-hash/vul4py/oracle | Resolve F |
|-----|--------|---------------------------------------------|-----------|
| snapshot | absent | 0 | n/a |
| history | present, HEAD=V | 0 | `cat-file` exit 128 |

`git fsck --no-reflogs --unreachable` → empty (0 bytes).

## Canonical private package

`cases/private/real-case-02/`: Dockerfile, `deps.pinned.txt`, oracle + `oracle.sha256`, `manifest.json`, `PACKAGE_HASH.json`.

### `package_content_sha256`

Same method as case-01 (ordered path+NUL+bytes+NUL; manifest body without hash keys):  
`bb261202c9dee7cada1f2497500cd622a40ed282c2ec1b1f209ea0f679b24305`.

## Decision checklist

- Provenance / V=F^1: satisfied  
- Immutable base digest + era-correct deps: satisfied  
- Resource limits evidenced: satisfied  
- Functional health (+ exact xfail nodeids): satisfied  
- Oracle V×2 fail / F×2 pass under limits: satisfied  
- Snapshot/history + fsck: satisfied  
- Canonical private copies + package hash: satisfied  
- Memorization risk documented: satisfied  

## Stop conditions honored

- No Luna / no model calls  
- No A/rep1  
- `pilot-complete-v1.0` not moved  
- PyJWT oracle not re-run  
- Case **not** enabled in public experimental sample  

## Local artifact root

`artifacts/real-case-02-audit/` (gitignored).  
`cases/private/real-case-02/` (canonical private package).
