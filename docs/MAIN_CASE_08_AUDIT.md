# Audit report — main-case-08 candidate (CVE-2024-22195 / Jinja)

- case_id: `main-case-08`
- candidate: CVE-2024-22195 / Jinja
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO** (pacote)
- analysis_inclusion: **false** (amostra de 15 ainda não congelada; 5/15 pacotes GO)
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
- package_content_sha256: `4156a5f6fbdb98983a95395bb3e0bb401a421aae8b9cecb626ed123253670da4`
- canonical_private_dir: `cases/private/main-case-08/`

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
| Repo | https://github.com/pallets/jinja |
| License at V | BSD-3-Clause (`LICENSE.rst`) |
| F | `7dd3680e6eea0d77fde024763657aa4d884ddb23` (merge `716795349a41d4983a9a4771f7d883c96ea17be7`) |
| V | `d84a1743e4158733222105ff3b9c9d5da108868f` |
| Relation | `V = F^1` (único pai) |
| Advisory | GHSA-h5c8-rqwp-cp95 |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2024-22195 |
| Versões | V e F reportam `3.1.3.dev0` |
| CWE | CWE-79 |
| History depth to V | 2,166 commits |

Propriedade: O filtro `xmlattr` do Jinja não deve permitir chaves de dicionário contendo espaços. Caso uma chave contenha espaços, deve lançar `ValueError`. No código vulnerável, chaves com espaços eram inseridas diretamente no HTML sem sanitização de espaços, permitindo injeção de múltiplos atributos HTML e manipuladores JavaScript (XSS).

## Build

| Item | Valor |
|---|---|
| Base | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Deps | `cases/private/main-case-08/deps.pinned.txt` |
| Vulnerable image Id | `sha256:7ef56e3f79ccf463f4e8df469ad1a56f6490754a9e0a500200933ca4ac5a49c5` |
| Fixed image Id | `sha256:aa3b9298fd46888de011644f9c9a3e6f8b3c2178e1bb6ce722a846a2ddfac350` |
| User | 65534:65534 |

## Runtime limits (evidência `docker inspect` do create)

network=none; user=65534:65534; NanoCpus=1000000000; Memory=1073741824; PidsLimit=128; ReadonlyRootfs=true; CapDrop=ALL; no-new-privileges; tmpfs=/tmp:rw,noexec,nosuid,size=64m,mode=1777. Timeout 180s no host.

## Oracle

Arquivo: `test_xmlattr_key_with_spaces_disallowed.py`  
`oracle.sha256` = `7ee74ebef21f2001fb4d0ec6abec1d5bd87a1ea5c5875409b5d4f100a80b0a40`

Não lê versão, git, fontes nem diffs. Testa puramente o comportamento do filtro `xmlattr` via `Environment.from_string`.

| Run | Exit | Resultado |
|---|---|---|
| V1 | 1 | AssertionError: ValueError not raised |
| V2 | 1 | AssertionError: ValueError not raised |
| F1 | 0 | ok (1 test passed) |
| F2 | 0 | ok (1 test passed) |

## Functional health

Comando: `pytest -p no:cacheprovider -k "not test_caches_template_based_on_mtime" tests/` sob limites e `--network none`.

| Revisão | Resultado |
|---|---|
| V | 841 passed, 1 deselected in 1.62s (exit 0) |
| F | 842 passed, 1 deselected in 1.69s (exit 0) |

*(Nota: o 1 teste desmarcado tenta executar `os.utime` em arquivos do fixture sob filesystem `--read-only`).*

## Leakage / truncamento

| Env | `.git` | Hits CVE/GHSA/Vul4Py/F-hash no worktree | Resolve F |
|---|---|---|---|
| snapshot | ausente | 0 | n/a |
| history | HEAD=V | 0 | `git cat-file -e F` exit 128 |

`git fsck --no-reflogs --unreachable`: vazio (0 bytes).

## Stop

Sem Luna. Caso pronto na gaveta privada, sem liberar jobs experimentais.
