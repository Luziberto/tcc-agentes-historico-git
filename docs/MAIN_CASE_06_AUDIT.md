# Audit report — main-case-06 candidate (CVE-2023-32681 / requests)

- case_id: `main-case-06`
- candidate: CVE-2023-32681 / requests
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO** (pacote)
- analysis_inclusion: **false** (amostra de 15 ainda não congelada; 4/15 pacotes GO)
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
- package_content_sha256: `1aa5ea0087544f4dbe134af437f7979936aeb3711771a3c4ebd6150347b498da`
- canonical_private_dir: `cases/private/main-case-06/`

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
| Repo | https://github.com/psf/requests |
| License at V | Apache-2.0 (`LICENSE`) |
| F | `74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5` |
| V | `302225334678490ec66b3614a9dddb8a02c5f4fe` |
| Relation | `V = F^1` (único pai) |
| Advisory | GHSA-j8r2-6x86-q33q |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2023-32681 |
| Versões | V e F reportam `2.30.0` |
| CWE | CWE-200 |
| History depth to V | 6,114 commits |

Propriedade: O gerenciador de requisições / redirecionamentos (`SessionRedirectMixin.rebuild_proxies`) não deve anexar o cabeçalho `Proxy-Authorization` nos cabeçalhos HTTP da requisição ao destino quando o esquema da URL for HTTPS. Em requisições HTTPS, a autenticação do proxy é tratada exclusivamente no handshake CONNECT do túnel TLS; incluir o cabeçalho na requisição encaminha credenciais do proxy em texto simples para o servidor de origem de destino.

## Build

| Item | Valor |
|---|---|
| Base | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Deps | `cases/private/main-case-06/deps.pinned.txt` |
| Vulnerable image Id | `sha256:88699cde102e5f24d83408923935640224c70f4d1b4aeb72a5e11617f67e780e` |
| Fixed image Id | `sha256:7b492e4aa96e1a5d65d2325b012baa7af633300fd67e730c5be479db4d7337bb` |
| User | 65534:65534 |

## Runtime limits (evidência `docker inspect` do create)

network=none; user=65534:65534; NanoCpus=1000000000; Memory=1073741824; PidsLimit=128; ReadonlyRootfs=true; CapDrop=ALL; no-new-privileges; tmpfs=/tmp:rw,noexec,nosuid,size=64m,mode=1777. Timeout 180s no host.

## Oracle

Arquivo: `test_proxy_authorization_leakage_on_https.py`  
`oracle.sha256` = `1fe17219eb2de5177ab599760e80af52dd92f1b6d8a8c22501cf1a902dd8f76f`

Não lê versão, git, fontes nem diffs. Testa puramente o comportamento de `rebuild_proxies` ao preparar uma requisição HTTPS com proxies configurados.

| Run | Exit | Resultado |
|---|---|---|
| V1 | 1 | AssertionError: 'Proxy-Authorization' unexpectedly found in {'Proxy-Authorization': 'Basic dXNlcjpzZWNyZXQ='} |
| V2 | 1 | AssertionError: 'Proxy-Authorization' unexpectedly found in {'Proxy-Authorization': 'Basic dXNlcjpzZWNyZXQ='} |
| F1 | 0 | ok (1 test passed) |
| F2 | 0 | ok (1 test passed) |

## Functional health

Comando: `pytest -p no:cacheprovider -k "not test_use_proxy_from_environment and not test_connect_timeout and not test_total_timeout_connect" tests/` sob limites e `--network none`.

| Revisão | Resultado |
|---|---|
| V | 567 passed, 14 skipped, 12 deselected, 1 xfailed (exit 0) |
| F | 567 passed, 14 skipped, 12 deselected, 1 xfailed (exit 0) |

*(Nota: os 12 testes desmarcados referem-se a testes que tentam conectar a IPs de rede externa não-roteáveis como 10.255.255.1 e falham em ambientes puramente isolados sem rede).*

## Leakage / truncamento

| Env | `.git` | Hits CVE/GHSA/Vul4Py/F-hash no worktree | Resolve F |
|---|---|---|---|
| snapshot | ausente | 0 | n/a |
| history | HEAD=V | 0 | `git cat-file -e F` exit 128 |

`git fsck --no-reflogs --unreachable`: vazio (0 bytes).

## Stop

Sem Luna. Caso pronto na gaveta privada, sem liberar jobs experimentais.
