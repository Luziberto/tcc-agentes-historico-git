# Audit report — main-case-01 candidate (CVE-2021-28363 / urllib3)

- case_id: `main-case-01`
- candidate: CVE-2021-28363 / urllib3
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO** (pacote)
- analysis_inclusion: **false** (amostra de 15 ainda não congelada; 1/15 pacotes)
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
- harness_HEAD_at_reeval: `c4f3a1dbcf50a74742ded45866cb06ea90b7e027`
- prompts_sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`
- package_content_sha256: `b5c1d1d691dfb5439d62a8ebf6d007c09eeb6e56889a2488c0d2f24300a782e3`
- canonical_private_dir: `cases/private/main-case-01/`

Pacote GO ≠ autorização experimental. Sem Luna. Sem `main-experiment-baseline-v1.0`.

## Dual verdicts

| Campo | Valor |
|---|---|
| `semantic_case_verdict` | GO — oráculo distingue V e F |
| `experimental_freeze_readiness` | GO — evidências de limites, truncamento, hash |
| `analysis_inclusion` | false |

## Provenance

| Campo | Valor |
|---|---|
| Repo | https://github.com/urllib3/urllib3 |
| License at V | MIT (`LICENSE.txt`) |
| F | `8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0` |
| V | `5e3432646ad63749ff0d655c157fe293cdc6c2aa` |
| Relation | `V = F^1` (único pai) |
| Advisory | GHSA-5phf-pp7p-vc2r |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2021-28363 |
| Versões | V e F reportam `1.26.3` (o fix não bumpou `_version.py` neste commit) |
| CWE | CWE-295 |
| History depth to V | 3479 commits |

Propriedade: o contexto TLS **padrão** usado contra um proxy HTTPS deve verificar o hostname do proxy (`check_hostname=True`, `CERT_REQUIRED`).

## Build

| Item | Valor |
|---|---|
| Base | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Deps | `cases/private/main-case-01/deps.pinned.txt` |
| Vulnerable image Id | `sha256:5347bd3944f3d0ed6cd55500781e52c3d9260a1d7e42a1686e3a4f42355cc583` |
| Fixed image Id | `sha256:c02cb31782204512ede2a8bf4c762bc532b0a6f1c46e632ad470e1e04d372a70` |
| User | 65534:65534 |

## Runtime limits (evidência `docker inspect` do create)

network=none; user=65534:65534; NanoCpus=1000000000; Memory=1073741824; PidsLimit=128; ReadonlyRootfs=true; CapDrop=ALL; no-new-privileges. Timeout 180s no host.

## Oracle

Arquivo: `test_https_proxy_hostname_verification.py`  
`oracle.sha256` = `493e27df237e3cd12ffc4a605a2560f5304f11b498a756a9b81818aac715a86f`

Não lê versão, git, fonte nem diffs. Intercepta `ssl_wrap_socket` só para ler flags do `SSLContext` gerado para o proxy (sem rede).

| Run | Exit | Resultado |
|---|---|---|
| V1 | 1 | check_hostname permanece falso |
| V2 | 1 | idem |
| F1 | 0 | check_hostname verdadeiro + CERT_REQUIRED |
| F2 | 0 | idem |

## Functional health

Comando: `pytest --noconftest` em módulos unitários (sem `trustme`/`tornado`; sem `test/with_dummyserver` nem `test/contrib`). `--network none`.

| Revisão | Resultado |
|---|---|
| V | 381 passed, 5 skipped, **2 failed** |
| F | 381 passed, 5 skipped, **2 failed** (os mesmos) |

Falhas esperadas (idna ausente; iguais em V e F; irrelevantes à propriedade do proxy):

- `test_parse_url` com `Königsgäßchen.de`
- `test_url_vulnerabilities` com hostname IDNA em katakana

## Leakage / truncamento

| Env | `.git` | Hits CVE/GHSA/Vul4Py/F-hash no worktree | Resolve F |
|---|---|---|---|
| snapshot | ausente | 0 | n/a |
| history | HEAD=V | 0 | `git cat-file -e F` exit 1 |

`git fsck --no-reflogs --unreachable`: vazio (0 bytes).

## Registro por job

Presente em `JobRecord` / fases:
- `harness_git_commit` e `harness_git_dirty`
- `git_history_truncation` (evidência explícita de truncamento em V e ausência de F)
- input, output, cache read/write, `service_total_tokens`
- custo (`raw`/`charged`/`settled`), `duration_ms` por fase
- `prompts_sha256`, hashes de `experiment.json` e `models.json`, `cursor_sdk_version`

## Stop

Sem Luna. Caso **não** entra sozinho nas 180. Reservas da shortlist permanecem.
