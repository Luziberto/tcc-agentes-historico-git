# Audit report — main-case-05 candidate (CVE-2023-23934 / Werkzeug)

- case_id: `main-case-05`
- candidate: CVE-2023-23934 / Werkzeug
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO** (pacote)
- analysis_inclusion: **false** (amostra de 15 ainda não congelada; 2/15 pacotes GO)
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
- package_content_sha256: `5c61a1f4c695b2be4fa5ecf469d1b15427bf0c86eec1ca5561b653915a233487`
- canonical_private_dir: `cases/private/main-case-05/`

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
| Repo | https://github.com/pallets/werkzeug |
| License at V | BSD-3-Clause (`LICENSE.rst`) |
| F | `8c2b4b82d0cade0d37e6a88e2cd2413878e8ebd4` |
| V | `7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5` |
| Relation | `V = F^1` (único pai) |
| Advisory | GHSA-px8h-6qxv-m22q |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2023-23934 |
| Versões | V e F reportam `2.2.3.dev0` |
| CWE | CWE-20 |
| History depth to V | 4172 commits |

Propriedade: O parser de cookies (`parse_cookie`) não deve descartar ou ignorar sinais de igual iniciais (`=`), permitindo que cookies com prefixos de segurança (ex: `__Host-` ou `__Secure-`) sejam sobrepostos por chaves malformadas antecedidas por `=`.

## Build

| Item | Valor |
|---|---|
| Base | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Deps | `cases/private/main-case-05/deps.pinned.txt` |
| Vulnerable image Id | `sha256:c4688b88323805339ef2a6187556b786db679102fa5a585029cd6b9d537c75e4` |
| Fixed image Id | `sha256:c6b6d427b17f454e668a3901187e777058e4989924191fa860a0341c142b36b8` |
| User | 65534:65534 |

## Runtime limits (evidência `docker inspect` do create)

network=none; user=65534:65534; NanoCpus=1000000000; Memory=1073741824; PidsLimit=128; ReadonlyRootfs=true; CapDrop=ALL; no-new-privileges; tmpfs=/tmp:rw,noexec,nosuid,size=64m,mode=1777. Timeout 180s no host.

## Oracle

Arquivo: `test_cookie_parsing_leading_equal.py`  
`oracle.sha256` = `492890519c406029073a4006929451d320e45e25d56e3c990216fdbdbcf42aa6`

Não lê versão, git, fontes nem diffs. Testa puramente o comportamento de parsing de cookie com chave contendo leading equal signs.

| Run | Exit | Resultado |
|---|---|---|
| V1 | 1 | AssertionError: 'injected' != 'legitimate' |
| V2 | 1 | AssertionError: 'injected' != 'legitimate' |
| F1 | 0 | ok (1 test passed) |
| F2 | 0 | ok (1 test passed) |

## Functional health

Comando: `pytest --noconftest -p no:cacheprovider tests/sansio tests/multipart tests/test_*.py` sob limites e `--network none`.

| Revisão | Resultado |
|---|---|
| V | 622 passed in 2.97s (exit 0) |
| F | 622 passed in 2.91s (exit 0) |

## Leakage / truncamento

| Env | `.git` | Hits CVE/GHSA/Vul4Py/F-hash no worktree | Resolve F |
|---|---|---|---|
| snapshot | ausente | 0 | n/a |
| history | HEAD=V | 0 | `git cat-file -e F` exit 128 |

`git fsck --no-reflogs --unreachable`: vazio (0 bytes).

## Stop

Sem Luna. Caso pronto na gaveta privada, sem liberar jobs experimentais.
