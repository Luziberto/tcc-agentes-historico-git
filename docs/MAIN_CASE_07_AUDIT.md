# Audit report — main-case-07 candidate (CVE-2023-37271 / RestrictedPython)

- case_id: `main-case-07`
- candidate: CVE-2023-37271 / RestrictedPython
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO** (pacote)
- analysis_inclusion: **false** (amostra de 15 ainda não congelada; 3/15 pacotes GO)
- model_calls: 0
- packaging_assistance:
```json
{
  "packaging_assistance_model": "gemini-3.7-flash",
  "usage_purpose": "case_packaging_pre_experiment",
  "experimental_model_call": false,
  "human_validation": "pending"
}
```
- prompts_sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`
- package_content_sha256: `203294e0bea262e49ea9570b9b94dd1b9dfa517b6d7ca51a34f3666eb5b3e7ed`
- canonical_private_dir: `cases/private/main-case-07/`

Pacote GO ≠ autorização experimental. Sem Luna. Sem `main-experiment-baseline-v1.0`.

## Dual verdicts

| Campo | Valor |
|---|---|
| `semantic_case_verdict` | GO — oráculo comportamental determinístico distingue V e F |
| `experimental_freeze_readiness` | GO — Docker pinado, limites verificados, truncamento limpo |
| `analysis_inclusion` | false |

## Provenance

| Campo | Valor |
|---|---|
| Repo | https://github.com/zopefoundation/RestrictedPython |
| License at V | ZPL-2.1 (`LICENSE.txt`) |
| F | `c8eca66ae49081f0016d2e1f094c3d72095ef531` |
| V | `b82d5821d1669ff56b4264c39b01e658a62875e9` |
| Relation | `V = F^1` (único pai) |
| Advisory | GHSA-wqc8-x2pr-7jqh |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2023-37271 |
| Versões | V e F reportam `7.0.dev0` |
| CWE | CWE-200 |
| History depth to V | 664 commits |

Propriedade: O compilador restrito (`compile_restricted_exec`) deve proibir o acesso a atributos de inspeção interna de geradores e frames (`gi_frame`, `f_back`, etc.), impedindo que código em execução no sandbox obtenha referências ao frame do chamador e escape do isolamento.

## Build

| Item | Valor |
|---|---|
| Base | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Deps | `cases/private/main-case-07/deps.pinned.txt` |
| Vulnerable image Id | `sha256:98f6435941df2647ee35b333ac53d30fb3c666f4b3f569a15364ce572d4566cd` |
| Fixed image Id | `sha256:51551618a8e8bfa8d06229c7c8170bc53e968514972f7ee7fd1d12a8bce5c726` |
| User | 65534:65534 |

## Runtime limits (evidência `docker inspect` do create)

network=none; user=65534:65534; NanoCpus=1000000000; Memory=1073741824; PidsLimit=128; ReadonlyRootfs=true; CapDrop=ALL; no-new-privileges; tmpfs=/tmp:rw,noexec,nosuid,size=64m,mode=1777. Timeout 180s no host.

## Oracle

Arquivo: `test_generator_frame_attribute_access_forbidden.py`  
`oracle.sha256` = `6ed7bf83cbb26cf5abd28414bdfbf39e9e5ca093a694a56998515a2cf1ea248a`

Não lê versão, git, fontes nem diffs. Testa puramente o comportamento do compilador restrito ao tentar compilar código com acesso a `gi_frame`.

| Run | Exit | Resultado |
|---|---|---|
| V1 | 1 | AssertionError: code object is not None (compilation succeeded) |
| V2 | 1 | AssertionError: code object is not None (compilation succeeded) |
| F1 | 0 | ok (1 test passed) |
| F2 | 0 | ok (1 test passed) |

## Functional health

Comando: `pytest -p no:cacheprovider tests/` sob limites e `--network none`.

| Revisão | Resultado |
|---|---|
| V | 270 passed, 2 skipped in 0.37s (exit 0) |
| F | 270 passed, 2 skipped in 0.36s (exit 0) |

## Leakage / truncamento

| Env | `.git` | Hits CVE/GHSA/Vul4Py/F-hash no worktree | Resolve F |
|---|---|---|---|
| snapshot | ausente | 0 | n/a |
| history | HEAD=V | 0 | `git cat-file -e F` exit 128 |

`git fsck --no-reflogs --unreachable`: vazio (0 bytes).

## Stop

Sem Luna. Caso pronto na gaveta privada, sem liberar jobs experimentais.
