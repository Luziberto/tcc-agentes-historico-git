# Audit report — main-case-12 candidate (CVE-2024-47874 / starlette)

- case_id: `main-case-12`
- candidate: CVE-2024-47874 / starlette
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO** (pacote)
- analysis_inclusion: **false** (amostra de 15 ainda não congelada; 6/15 pacotes GO)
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
- package_content_sha256: `efe968a1638f818a119d4717f19312d97f3df22b3bf07e809576f94a54e122f8`
- canonical_private_dir: `cases/private/main-case-12/`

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
| Repo | https://github.com/encode/starlette |
| License at V | BSD-3-Clause (`LICENSE.md`) |
| F | `fd038f3070c302bff17ef7d173dbb0b007617733` |
| V | `e11684013fe5ca084f5bd4e54830512a4dff9618` |
| Relation | `V = F^1` (único pai) |
| Advisory | GHSA-74m5-2c7w-9w3x |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2024-47874 |
| Versões | V e F reportam `0.39.2` |
| CWE | CWE-400 |
| History depth to V | 2,126 commits |

Propriedade: O parser de formulários multipart (`MultiPartParser`) deve limitar o tamanho individual de partes de campos não-arquivo (`max_part_size = 1024 * 1024`), lançando `MultiPartException` quando uma parte exceder 1MB. Na versão vulnerável, partes de texto acumulavam bytes ilimitados na memória RAM sem validação de limite de tamanho de parte, possibilitando consumo descontrolado de memória e DoS.

## Build

| Item | Valor |
|---|---|
| Base | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Deps | `cases/private/main-case-12/deps.pinned.txt` |
| Vulnerable image Id | `sha256:3e49ab53fa0355d49052ec9dd4c6a259a82764ae28cb070ed7a8883f750f1053` |
| Fixed image Id | `sha256:6e7997955e26f3e03bbbc8cff92430a7d8d8ecaf696fdf7f26f75e3d0e929a8f` |
| User | 65534:65534 |

## Runtime limits (evidência `docker inspect` do create)

network=none; user=65534:65534; NanoCpus=1000000000; Memory=1073741824; PidsLimit=128; ReadonlyRootfs=true; CapDrop=ALL; no-new-privileges; tmpfs=/tmp:rw,noexec,nosuid,size=64m,mode=1777. Timeout 180s no host.

## Oracle

Arquivo: `test_multipart_part_size_limit.py`  
`oracle.sha256` = `3be95a017b3e7de6322529f6fb7e0a283cbfdc1418b86a16a3e8fea810cc2cbf`

Não lê versão, git, fontes nem diffs. Testa puramente o comportamento do `MultiPartParser` ao processar uma parte que ultrapassa 1MB.

| Run | Exit | Resultado |
|---|---|---|
| V1 | 1 | AssertionError: MultiPartException not raised |
| V2 | 1 | AssertionError: MultiPartException not raised |
| F1 | 0 | ok (1 test passed) |
| F2 | 0 | ok (1 test passed) |

## Functional health

Comando: `pytest -p no:cacheprovider -k "not test_lifespan_with_on_events" tests/` sob limites e `--network none`.

| Revisão | Resultado |
|---|---|
| V | 843 passed, 2 deselected, 4 xfailed in 6.39s (exit 0) |
| F | 847 passed, 2 deselected, 4 xfailed in 6.66s (exit 0) |

## Leakage / truncamento

| Env | `.git` | Hits CVE/GHSA/Vul4Py/F-hash no worktree | Resolve F |
|---|---|---|---|
| snapshot | ausente | 0 | n/a |
| history | HEAD=V | 0 | `git cat-file -e F` exit 128 |

`git fsck --no-reflogs --unreachable`: vazio (0 bytes).

## Stop

Sem Luna. Caso pronto na gaveta privada, sem liberar jobs experimentais.
