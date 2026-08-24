# Audit report — main-case-01 candidate (CVE-2021-28363 / urllib3)

- case_id: `main-case-01`
- candidate: CVE-2021-28363 / urllib3
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **CONDITIONAL_GO** (`experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`)
- analysis_inclusion: **false** (amostra de 15 aguarda congelamento oficial)
- experimental_model_calls: 0
- experimental_model_calls_by_model:
```json
{
  "gpt-5.6-luna": 0
}
```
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
- canonical_private_dir: `cases/private/main-case-01/`

Pacote GO ≠ autorização experimental. Sem Luna. Sem `main-experiment-baseline-v1.0`.

## 1. Dual Verdicts & Status

| Campo | Valor |
|---|---|
| `semantic_case_verdict` | GO — oráculo comportamental determinístico |
| `experimental_freeze_ready` | false (aguardando aprovação formal de revisão humana) |
| `freeze_review_status` | pending_human_validation |
| `analysis_inclusion` | false |

## 2. Proveniência e Genealogia V/F

| Campo | Valor |
|---|---|
| Repositório Upstream | https://github.com/urllib3/urllib3 |
| Licença em V | MIT (`LICENSE.txt`) |
| Commit F (Fix) | `8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0` |
| Commit V (Vulnerável) | `5e3432646ad63749ff0d655c157fe293cdc6c2aa` |
| Relação Histórica | `V = F^1` (único pai no histórico) |
| Advisory Oficial | GHSA-5phf-pp7p-vc2r |
| NVD | https://nvd.nist.gov/vuln/detail/CVE-2021-28363 |
| Versões | V reporta `1.26.3`, F reporta `1.26.3` |
| CWE | CWE-295 (Improper Certificate Validation) |

Propriedade: o contexto TLS padrão usado contra um proxy HTTPS deve verificar o hostname do proxy (`check_hostname=True`, `CERT_REQUIRED`).

## 3. Isolamento e Limites Canônicos

| Item | Valor |
|---|---|
| Imagem Base | `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f` |
| Imagem Vulnerável | `tcc-pilot/main-case-01:vulnerable` |
| Imagem Corrigida | `tcc-pilot/main-case-01:fixed` |
| Usuário | `65534:65534` (nobody:nogroup) |
| Sistema de Arquivos | `--read-only` com `--tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777` |
| Rede | `--network none` |
| Limites de Validação Prévia | `1 CPU / 1 GB / 128 PIDs` |
| Limites Canônicos de Preflight | `1 CPU / 1 GB / 128 PIDs` |
| Resultado do Preflight Canônico | **PASS** (`cases/private/main-case-01/CANONICAL_PREFLIGHT.json`) |

## 4. Oráculo Comportamental Determinístico

- Arquivo: `cases/private/main-case-01/test_https_proxy_hostname_verification.py`
- Execuções sob limites canônicos:
  - V Run 1: **FAIL (Exit 1)** em 0.45s (AssertionError: False is not true)
  - V Run 2: **FAIL (Exit 1)** em 0.40s
  - F Run 1: **PASS (Exit 0)** em 0.47s
  - F Run 2: **PASS (Exit 0)** em 0.37s
- 100% determinístico sem limiares temporais.

## 5. Suíte Funcional do Projeto

- Comando: `python3 -m pytest --noconftest -p no:cacheprovider -k "not test_parse_url and not test_url_vulnerabilities" test/test_util.py test/test_poolmanager.py test/test_response.py`
- Resultado V: PASS (381 passed, 5 skipped em 1.08s)
- Resultado F: PASS (381 passed, 5 skipped em 1.26s)

## 6. Truncamento Git e Não-Vazamento

- HEAD em V: `5e3432646ad63749ff0d655c157fe293cdc6c2aa`
- Commit F (`8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0`): irresolvível no grafo de V (`git cat-file -e F` retorna exit 128).
- Varredura de vazamento: 0 ocorrências de CVE, GHSA, commit F ou oráculo privado no workspace de V.
