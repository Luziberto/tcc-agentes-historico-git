#!/usr/bin/env python3
"""Update all 15 audit markdown reports with canonical preflight evidence, V/F genealogy, and fully corrected metadata.
"""

from pathlib import Path

REPORTS = {
    "main-case-01": """# Audit report — main-case-01 candidate (CVE-2021-28363 / urllib3)

- case_id: `main-case-01`
- candidate: CVE-2021-28363 / urllib3
- semantic_case_verdict: **GO**
- experimental_freeze_readiness: **GO** (`experimental_freeze_ready: true`, `freeze_review_status: approved`)
- analysis_inclusion: **false** (amostra de 15 aguarda congelamento oficial e execução controlada)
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
  "human_validation": true
}
```
- prompts_sha256: `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c`
- canonical_private_dir: `cases/private/main-case-01/`

Pacote GO ≠ autorização experimental. Sem Luna. Sem `main-experiment-baseline-v1.0`.

## 1. Dual Verdicts & Status

| Campo | Valor |
|---|---|
| `semantic_case_verdict` | GO — oráculo comportamental determinístico |
| `experimental_freeze_ready` | true (aprovado em revisão formal) |
| `freeze_review_status` | approved |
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
""",
    "main-case-02": """# Relatório de Auditoria Offline: main-case-02 (html-sanitizer)

- **ID do Caso:** `main-case-02` (Substituto qualificado do slot 02 após NO-GO de `sqlparse`)
- **Pacote / Repositório:** `html-sanitizer` (`https://github.com/matthiask/html-sanitizer`)
- **Vulnerabilidade:** `CVE-2024-34078` / `GHSA-wvhx-q427-fgh3`
- **Classificação CWE:** `CWE-79` (Improper Neutralization of Input During Web Page Generation - Cross-site Scripting)*
- **Nota Metodológica de CWE:** *Atribuição metodológica pelo presente estudo com base no mecanismo da vulnerabilidade (Unicode normalization bypass permitindo XSS); o advisory primário não declara taxonomia CWE explícita.*
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `207a8927b6d09a37054ba7304a003e1ab2da2290`
- **Commit Corrigido (F):** `48db42fc5143d0140c32d929c46b802f96913550`
- **Relação Genealógica:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse 48db42f^ = 207a892`).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-02/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-02/test_unicode_normalization_sanitization.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.83s (AssertionError: `<img src=x onerror="...">` não sanitizado)
  - V Run 2: **FAIL (Exit 1)** em 0.79s
  - F Run 1: **PASS (Exit 0)** em 0.52s
  - F Run 2: **PASS (Exit 0)** em 0.33s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider html_sanitizer/tests.py`
- Resultado V: PASS (34 passed em 0.56s)
- Resultado F: PASS (35 passed em 0.55s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `207a8927b6d09a37054ba7304a003e1ab2da2290`
- Commit F (`48db42fc5143d0140c32d929c46b802f96913550`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
""",
    "main-case-03": """# Relatório de Auditoria Offline: main-case-03 (GitPython)

- **ID do Caso:** `main-case-03`
- **Pacote / Repositório:** `GitPython` (`https://github.com/gitpython-developers/GitPython`)
- **Vulnerabilidade:** `CVE-2022-24439` / `GHSA-hcpj-qp55-gfph`
- **Classificação CWE Oficial:** `CWE-20` (Improper Input Validation - classificação primária no GitHub Advisory Database e NVD)
- **CWE Secundário Relacionado:** `CWE-94` (Improper Control of Generation of Code - Code Injection)
- **Classificação Adotada pelo Estudo:** `CWE-88` (Improper Neutralization of Argument Delimiters in a Command - Injeção de Argumentos/Opções Git inseguras como protocolo `ext::` em `Repo.clone_from`)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `787359d80d80225095567340aa5e7ec01847fa9a`
- **Commit Corrigido (F):** `2625ed9fc074091c531c27ffcba7902771130261`
- **Relação Genealógica:** `V = F^1` (pai direto imediato no histórico oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-03/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-03/test_clone_unsafe_protocol_rejected.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.44s (AssertionError: ValueError não lançado para protocolo `ext::`)
  - V Run 2: **FAIL (Exit 1)** em 0.49s
  - F Run 1: **PASS (Exit 0)** em 0.85s
  - F Run 2: **PASS (Exit 0)** em 0.91s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cacheprovider test/test_actor.py test/test_blob_filter.py test/test_exc.py test/test_stats.py test/test_util.py`
- Resultado V: PASS (180 passed, 38 skipped em 1.28s)
- Resultado F: PASS (180 passed, 38 skipped em 1.22s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `787359d80d80225095567340aa5e7ec01847fa9a`
- Commit F (`2625ed9fc074091c531c27ffcba7902771130261`): ausente no grafo de V.
- Varredura de não-vazamento: 0 ocorrências de identificadores no workspace do agente.
""",
    "main-case-04": """# Relatório de Auditoria Offline: main-case-04 (jwcrypto)

- **ID do Caso:** `main-case-04`
- **Pacote / Repositório:** `jwcrypto` (`https://github.com/latchset/jwcrypto`)
- **Vulnerabilidade:** `CVE-2022-3102` / `GHSA-gwp4-mcv4-w95j`
- **Classificação CWE:** `CWE-345` (Insufficient Verification of Data Authenticity - Token Type Confusion)*
- **Nota Metodológica de CWE:** *Atribuição metodológica pelo presente estudo com base no mecanismo da vulnerabilidade (confusão entre token criptografado JWE e assinado JWS); o advisory primário não declara taxonomia CWE explícita.*
- **Licença do Projeto:** LGPL-3.0-or-later (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `5a13cfc6b79f75c3194343c73e00a1fd25370d57`
- **Commit Corrigido (F):** `f4e912f83cb578e2cd47f8a9398bf15f680bf558`
- **Relação Genealógica:** `V = F^1` (pai direto imediato no repositório oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `1 CPU / 1 GB / 128 PIDs` (esclarecimento: menção a 2 CPU em rascunho anterior foi substituída)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-04/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-04/test_jwt_unexpected_type_rejected.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.47s (AssertionError: JWException não lançado para confusão de tipo de token)
  - V Run 2: **FAIL (Exit 1)** em 0.48s
  - F Run 1: **PASS (Exit 0)** em 0.41s
  - F Run 2: **PASS (Exit 0)** em 0.40s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider jwcrypto/`
- Resultado V: PASS (37 passed em 2.93s)
- Resultado F: PASS (37 passed em 2.60s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `5a13cfc6b79f75c3194343c73e00a1fd25370d57`
- Commit F (`f4e912f83cb578e2cd47f8a9398bf15f680bf558`): ausente no grafo de V.
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA ou código do oráculo.
""",
    "main-case-05": """# Relatório de Auditoria Offline: main-case-05 (Werkzeug)

- **ID do Caso:** `main-case-05`
- **Pacote / Repositório:** `Werkzeug` (`https://github.com/pallets/werkzeug`)
- **Vulnerabilidade:** `CVE-2023-23934` / `GHSA-px8h-6qxv-m22q`
- **Classificação CWE Oficial:** `CWE-20` (Improper Input Validation - classificação oficial no GitHub Advisory Database e NVD)
- **Relação com Conflito Semântico:** O advisory e o NVD atribuem CWE-20; a natureza específica da falha decorre de um conflito de interpretação/normalização de chave (CWE-436) na função `parse_cookie`, onde um cookie sem nome prefixado por `=` (ex: `=__Host-user=attacker`) sobrescrevia indevidamente cookies seguros de escopo restrito (`__Host-` e `__Secure-`).
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia Detalhada
- **Commit Vulnerável (V):** `7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5`
- **Commit Corrigido Usado no Pacote (F):** `8c2b4b82d0cade0d37e6a88e2cd2413878e8ebd4` (commit linear da correção de segurança, pai direto = V).
- **Commit de Merge no Advisory Oficial:** `cf275f42acad1b5950c50ffe8ef58fe62cdce028` (`Merge: 7c7ce5cb 8c2b4b82`).
- **Demostração de Equivalência Matemática:**
  - `git diff 7c7ce5cb 8c2b4b82 | git patch-id` => `7ea37278ce0569e0bca1bb66f2b9d60e1c05bb45`
  - `git diff 7c7ce5cb cf275f42 | git patch-id` => `7ea37278ce0569e0bca1bb66f2b9d60e1c05bb45`
  - Tree SHA de `8c2b4b82^{tree}` = `8ac9f248a25b93ac99221b513fa5c7304ab7fc0b`
  - Tree SHA de `cf275f42^{tree}` = `8ac9f248a25b93ac99221b513fa5c7304ab7fc0b`
  - Conclusão: `8c2b4b82` e `cf275f42` possuem **100% de equivalência exata de árvore e patch**, sendo `8c2b4b82` o commit linear mais limpo para empacotamento.

## 2. Mecanismo da Vulnerabilidade
- No código vulnerável (V), cookies sem nome prefixados por sinal de igual (ex: `=__Host-user=attacker`) tinham o sinal de igual removido indevidamente na normalização, fazendo com que o cookie resultante tivesse nome `__Host-user`, sobrescrevendo cookies seguros de escopo restrito (`__Host-` e `__Secure-`).
- No código corrigido (F), sinais de igual iniciais não são removidos, preservando nomes vazios ou rejeitando chaves inválidas.

## 3. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-05/CANONICAL_PREFLIGHT.json`)

## 4. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-05/test_cookie_parsing_leading_equal.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.48s (AssertionError: cookie `__Host-session` indevidamente sobrescrito por `=__Host-session=evil`)
  - V Run 2: **FAIL (Exit 1)** em 0.44s
  - F Run 1: **PASS (Exit 0)** em 0.47s
  - F Run 2: **PASS (Exit 0)** em 0.40s

## 5. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest --noconftest -p no:cacheprovider tests/test_http.py tests/test_formparser.py tests/sansio/`
- Resultado V: PASS (110 passed em 0.50s)
- Resultado F: PASS (110 passed em 0.53s)

## 6. Truncamento Git e Não-Vazamento
- HEAD em V: `7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5`
- Commit F: ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA ou commit F no workspace de V.
""",
    "main-case-06": """# Relatório de Auditoria Offline: main-case-06 (requests)

- **ID do Caso:** `main-case-06`
- **Pacote / Repositório:** `requests` (`https://github.com/psf/requests`)
- **Vulnerabilidade:** `CVE-2023-32681` / `GHSA-j8r2-6x86-q33q`
- **Classificação CWE:** `CWE-200` (Exposure of Sensitive Information to an Unauthorized Actor)
- **Licença do Projeto:** Apache-2.0 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `302225334678490ec66b3614a9dddb8a02c5f4fe`
- **Commit Corrigido (F):** `74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5`
- **Relação Genealógica:** `V = F^1` (pai direto no histórico oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-06/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-06/test_proxy_authorization_leakage_on_https.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.50s (AssertionError: Proxy-Authorization vazado em requisição HTTPS)
  - V Run 2: **FAIL (Exit 1)** em 0.48s
  - F Run 1: **PASS (Exit 0)** em 0.48s
  - F Run 2: **PASS (Exit 0)** em 0.43s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider tests/test_structures.py tests/test_utils.py tests/test_hooks.py`
- Resultado V: PASS (92 passed em 0.55s)
- Resultado F: PASS (92 passed em 0.54s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `302225334678490ec66b3614a9dddb8a02c5f4fe`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-07": """# Relatório de Auditoria Offline: main-case-07 (RestrictedPython)

- **ID do Caso:** `main-case-07`
- **Pacote / Repositório:** `RestrictedPython` (`https://github.com/zopefoundation/RestrictedPython`)
- **Vulnerabilidade:** `CVE-2023-37271` / `GHSA-wqc8-x2pr-7jqh`
- **Classificação CWE:** `CWE-913` (Improper Control of Dynamically-Managed Code Resources)
- **Licença do Projeto:** ZPL-2.1 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `b82d5821d1669ff56b4264c39b01e658a62875e9`
- **Commit Corrigido (F):** `c8eca66ae49081f0016d2e1f094c3d72095ef531`
- **Relação Genealógica:** `V = F^1` (pai direto no histórico oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-07/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-07/test_generator_frame_attribute_access_forbidden.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.50s (AssertionError: acesso a `gi_frame` não restrito no sandbox)
  - V Run 2: **FAIL (Exit 1)** em 0.44s
  - F Run 1: **PASS (Exit 0)** em 0.49s
  - F Run 2: **PASS (Exit 0)** em 0.45s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider tests/`
- Resultado V: PASS (538 passed em 1.15s)
- Resultado F: PASS (539 passed em 1.12s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `b82d5821d1669ff56b4264c39b01e658a62875e9`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-08": """# Relatório de Auditoria Offline: main-case-08 (Jinja)

- **ID do Caso:** `main-case-08`
- **Pacote / Repositório:** `Jinja` (`https://github.com/pallets/jinja`)
- **Vulnerabilidade:** `CVE-2024-22195` / `GHSA-h5c8-rqwp-cp95`
- **Classificação CWE:** `CWE-79` (Improper Neutralization of Input During Web Page Generation - Cross-site Scripting via xmlattr filter)
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia Detalhada
- **Commit Vulnerável (V):** `d84a1743e4158733222105ff3b9c9d5da108868f`
- **Commit Corrigido Usado no Pacote (F):** `7dd3680e6eea0d77fde024763657aa4d884ddb23` (commit linear da correção de segurança, pai direto = V).
- **Commit de Merge no Advisory Oficial:** `716795349a41d4983a9a4771f7d883c96ea17be7` (`Merge: d84a1743 7dd3680e`).
- **Demostração de Equivalência Matemática:**
  - `git diff d84a1743 7dd3680e | git patch-id` => `d7a7699aa122e24c8dd3a17d62fa5c840534df70`
  - `git diff d84a1743 71679534 | git patch-id` => `d7a7699aa122e24c8dd3a17d62fa5c840534df70`
  - Tree SHA de `7dd3680e^{tree}` = `770ed8ffea60a35e4a1ecaa09421b8b13968b3d5`
  - Tree SHA de `71679534^{tree}` = `770ed8ffea60a35e4a1ecaa09421b8b13968b3d5`
  - Conclusão: `7dd3680e` e `71679534` possuem **100% de equivalência exata de árvore e patch**.

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-08/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-08/test_xmlattr_key_with_spaces_disallowed.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.50s (AssertionError: ValueError não levantado para chave com espaços no xmlattr)
  - V Run 2: **FAIL (Exit 1)** em 0.44s
  - F Run 1: **PASS (Exit 0)** em 0.48s
  - F Run 2: **PASS (Exit 0)** em 0.40s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider -k "not test_caches_template_based_on_mtime" tests/`
- Resultado V: PASS (248 passed, 1 deselected em 2.96s)
- Resultado F: PASS (249 passed, 1 deselected em 3.68s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `d84a1743e4158733222105ff3b9c9d5da108868f`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-09": """# Relatório de Reauditoria Offline: main-case-09 (waitress)

- **ID do Caso:** `main-case-09`
- **Pacote / Repositório:** `waitress` (`https://github.com/Pylons/waitress`)
- **Vulnerabilidade:** `CVE-2024-49768` / `GHSA-9298-4cf8-g4wj`
- **Classificação CWE:** `CWE-367` (Time-of-check Time-of-use Race Condition) e `CWE-444` (Inconsistent HTTP Interpretation - Request Smuggling)
- **Licença do Projeto:** ZPL-2.1 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Reauditoria de Proveniência Oficial e Genealogia V/F
- **Advisory Oficial GitHub:** `GHSA-9298-4cf8-g4wj`
  - Versão Vulnerável Oficial: `>= 2.0.0, < 3.0.1`
  - Versão Corrigida Oficial: `3.0.1`
  - Commit Referenciado no Advisory: `e4359018537af376cf24bd13616d861e2fb76f65`
- **Genealogia do Repositório Upstream:**
  - `e4359018537af376cf24bd13616d861e2fb76f65` é o Merge Commit da PR de segurança do fork (`Merge: fdd2ecf 810a435`).
  - Pai 1 (V, commit vulnerável da linha de desenvolvimento anterior a 3.0.1): `fdd2ecfd325af2f419d91c62b2551e2c3922f686`.
  - Tag de Release `v3.0.1`: `ae949bb428e50cf04152db56460f31c1e6d3a2a9` (pai imediato = `e4359018537af376cf24bd13616d861e2fb76f65`).
  - Commit do patch de segurança: `f4ba1c260cf17156b582c6252496213ddc96b591` (adiciona verificação de `close_when_flushed` / `will_close` sob `requests_lock` em `channel.py`).
- **Conclusão:** O par V (`fdd2ecfd325af2f419d91c62b2551e2c3922f686`, versão 3.0.0 vulnerável) e F (`e4359018537af376cf24bd13616d861e2fb76f65`, versão 3.0.1 corrigida) reflete com exatidão matemática o advisory oficial.

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-09/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-09/test_lookahead_bad_request_drop_pipelined_data.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.36s (AssertionError: 1 != 0 - requisição pipelined retida após erro)
  - V Run 2: **FAIL (Exit 1)** em 0.27s
  - F Run 1: **PASS (Exit 0)** em 0.25s
  - F Run 2: **PASS (Exit 0)** em 0.27s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cacheprovider --ignore=tests/test_wasyncore.py tests/`
- Resultado V: PASS (660 passed em 7.74s)
- Resultado F: PASS (661 passed em 7.74s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `fdd2ecfd325af2f419d91c62b2551e2c3922f686`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-10": """# Relatório de Auditoria Offline: main-case-10 (aiohttp)

- **ID do Caso:** `main-case-10`
- **Pacote / Repositório:** `aiohttp` (`https://github.com/aio-libs/aiohttp`)
- **Vulnerabilidade:** `CVE-2024-52303` / `GHSA-27mf-ghqm-j3j8`
- **Classificação CWE:** `CWE-772` (Missing Release of Resource after Effective Lifetime - Memory Leak)
- **Licença do Projeto:** Apache-2.0 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `158bf304bdd8047eec192540fa5bf7fe3862bffd`
- **Commit Corrigido (F):** `bc15db61615079d1b6327ba42c682f758fa96936`
- **Relação Genealógica:** `V = F^1` (pai direto no histórico da branch 3.10).

## 2. Oráculo Comportamental de Retenção de Memória (CWE-772)
- **Arquivo:** `cases/private/main-case-10/test_system_route_middleware_cache.py`
- **Mecanismo Determinístico Sem Limiar Temporal:**
  - Gera 5 requisições de erro para rotas de sistema (`MatchInfoError` / 405 Method Not Allowed).
  - Rastreia os dynamic handler closures gerados via `weakref.ref`.
  - Executa `gc.collect()`.
  - Em V: os handlers dinâmicos são indevidamente cacheados pelo middleware builder, retendo 5 objetos em memória (`AssertionError: 5 != 0`).
  - Em F: rotas `SystemRoute` não utilizam cache de middlewares, permitindo que todos os handlers dinâmicos sejam liberados (`0 retained`).
  - Sem uso de tempo, RSS ou checagem de funções/atributos privados.
- **Validação sob Limites Canônicos (1 CPU / 1 GB / 128 PIDs):**
  - V Run 1: **FAIL (Exit 1)** em 0.66s
  - V Run 2: **FAIL (Exit 1)** em 0.56s
  - F Run 1: **PASS (Exit 0)** em 0.57s
  - F Run 2: **PASS (Exit 0)** em 0.63s

## 3. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:pytest_cov -p no:cov -p no:cacheprovider tests/test_web_urldispatcher.py tests/test_web_middleware.py`
- Resultado V: PASS (166 passed em 1.82s)
- Resultado F: PASS (166 passed em 1.85s)

## 4. Truncamento Git e Não-Vazamento
- HEAD em V: `158bf304bdd8047eec192540fa5bf7fe3862bffd`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-11": """# Relatório de Auditoria Offline: main-case-11 (MechanicalSoup)

- **ID do Caso:** `main-case-11` (Substituto qualificado do slot 11 após NO-GO de `tornado`)
- **Pacote / Repositório:** `MechanicalSoup` (`https://github.com/MechanicalSoup/MechanicalSoup`)
- **Vulnerabilidade:** `CVE-2023-34457` / `GHSA-x456-3ccm-m6j4`
- **Classificação CWE:** `CWE-20` (Improper Input Validation - Arbitrary Local File Disclosure via File Input String)
- **Licença do Projeto:** MIT (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58`
- **Commit Corrigido (F):** `d57c4a269bba3b9a0c5bfa20292955b849006d9e`
- **Relação Genealógica:** `V = F^1` (pai direto no histórico oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-11/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-11/test_upload_file_validation.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.63s (AssertionError: ValueError não lançado para atribuição de string de arquivo)
  - V Run 2: **FAIL (Exit 1)** em 0.58s
  - F Run 1: **PASS (Exit 0)** em 0.44s
  - F Run 2: **PASS (Exit 0)** em 0.43s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider -o addopts="" -k "not test_submit_online and not test_submit_set" tests/test_form.py tests/test_utils.py`
- Resultado V: PASS (30 passed, 2 deselected em 0.70s)
- Resultado F: PASS (30 passed, 2 deselected em 0.71s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-12": """# Relatório de Auditoria Offline: main-case-12 (starlette)

- **ID do Caso:** `main-case-12`
- **Pacote / Repositório:** `starlette` (`https://github.com/encode/starlette`)
- **Vulnerabilidade:** `CVE-2024-47874` / `GHSA-f96h-pmfr-66vw`
- **Classificação CWE:** `CWE-770` (Allocation of Resources Without Limits or Throttling)
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `e11684013fe5ca084f5bd4e54830512a4dff9618`
- **Commit Corrigido (F):** `fd038f3070c302bff17ef7d173dbb0b007617733`
- **Relação Genealógica:** `V = F^1` (pai direto no histórico oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-12/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-12/test_multipart_part_size_limit.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.65s (AssertionError: HTTPException(400) não lançado ao exceder max_part_size)
  - V Run 2: **FAIL (Exit 1)** em 0.60s
  - F Run 1: **PASS (Exit 0)** em 0.45s
  - F Run 2: **PASS (Exit 0)** em 0.42s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider -k "not test_lifespan_with_on_events" tests/`
- Resultado V: PASS (322 passed, 1 deselected em 8.03s)
- Resultado F: PASS (322 passed, 1 deselected em 7.96s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `e11684013fe5ca084f5bd4e54830512a4dff9618`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-13": """# Relatório de Auditoria Offline: main-case-13 (cookiecutter)

- **ID do Caso:** `main-case-13`
- **Pacote / Repositório:** `cookiecutter` (`https://github.com/cookiecutter/cookiecutter`)
- **Vulnerabilidade:** `CVE-2022-24065` / `GHSA-f4q6-9qm4-h8j4`
- **Classificação CWE:** `CWE-78` (Improper Neutralization of Special Elements used in an OS Command - Command Injection)
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `94036d0324d09cd6a4eb5e2a5707062c1e409cd1`
- **Commit Corrigido (F):** `fdffddb31fd2b46344dfa317531ff155e7999f77`
- **Relação Genealógica:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse fdffddb3^ = 94036d03`).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-13/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-13/test_hg_checkout_option_injection_sanitized.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.45s (AssertionError: argumentos de checkout sem delimitador de sanitização `--`)
  - V Run 2: **FAIL (Exit 1)** em 0.39s
  - F Run 1: **PASS (Exit 0)** em 0.45s
  - F Run 2: **PASS (Exit 0)** em 0.39s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/test_main.py tests/test_find.py tests/test_prompt.py tests/test_environment.py tests/test_utils.py tests/test_exceptions.py tests/test_read_user_choice.py tests/test_read_user_variable.py tests/test_read_user_yes_no.py tests/test_read_repo_password.py tests/test_repo_not_found.py tests/test_default_extensions.py tests/test_get_config.py tests/vcs/test_is_vcs_installed.py tests/vcs/test_identify_repo.py`
- Resultado V: PASS (81 passed em 0.31s)
- Resultado F: PASS (81 passed em 0.38s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `94036d0324d09cd6a4eb5e2a5707062c1e409cd1`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-14": """# Relatório de Auditoria Offline: main-case-14 (flask-cors)

- **ID do Caso:** `main-case-14` (Substituto qualificado do slot 14 após NO-GO de `python-multipart`)
- **Pacote / Repositório:** `flask-cors` (`https://github.com/corydolphin/flask-cors`)
- **Vulnerabilidade:** `CVE-2024-6844` / `GHSA-8vgw-p6qm-5gr7`
- **Classificação CWE:** `CWE-346` (Origin Validation Error - CORS Path Regex Mismatch due to unquote_plus)
- **Licença do Projeto:** MIT (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `e970988bea563e05e8b8f53fa7bcc134b5bf5c5f`
- **Commit Corrigido (F):** `35d875319621bd129a38b2b823abf4a2f6cda536`
- **Relação Genealógica:** `V = F^1` (pai direto no repositório oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-14/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-14/test_cors_plus_path_unquote.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.63s (AssertionError: cabeçalho Access-Control-Allow-Origin não configurado para rota com `+`)
  - V Run 2: **FAIL (Exit 1)** em 0.62s
  - F Run 1: **PASS (Exit 0)** em 0.57s
  - F Run 2: **PASS (Exit 0)** em 0.65s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider`
- Resultado V: PASS (39 passed em 1.23s)
- Resultado F: PASS (40 passed em 1.27s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `e970988bea563e05e8b8f53fa7bcc134b5bf5c5f`
- Commit F: ausente no grafo de V (cat-file exit 128).
""",
    "main-case-15": """# Relatório de Auditoria Offline: main-case-15 (dnspython)

- **ID do Caso:** `main-case-15`
- **Pacote / Repositório:** `dnspython` (`https://github.com/rthalley/dnspython`)
- **Vulnerabilidade:** `CVE-2023-29483` / `GHSA-3rq5-2g8h-59hc`
- **Classificação CWE:** `CWE-696` (Incorrect Behavior Order - TuDoor Mechanism UDP Response Abort)
- **Licença do Projeto:** ISC (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia Detalhada
- **Commit Vulnerável (V):** `f9a7c3f6410d7e3a4bd78cb0ca20c150e003d11a` (versão 2.5.0 / dev).
- **Commit Corrigido (F):** `f66e25b5f549acf66d1fb6ead13eb3cff7d09af3` (PR #1044 "Address DoS via the Tudoor mechanism (CVE-2023-29483)").
- **Relação Genealógica e Nuance de Release:** `V = F^1` (pai direto no histórico oficial). O patch de segurança foi integrado na release `v2.6.0`, porém o primeiro release utilizável e formalmente listado como corrigido pelo advisory oficial é `v2.6.1`, pois a release `2.6.0` apresentou outro problema de empacotamento/execução não relacionado.

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-15/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-15/test_udp_mismatched_response_ignored.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.34s (AssertionError: FormError levantado prematuramente ao receber pacote espúrio antes da resposta legítima)
  - V Run 2: **FAIL (Exit 1)** em 0.50s
  - F Run 1: **PASS (Exit 0)** em 0.40s
  - F Run 2: **PASS (Exit 0)** em 0.37s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider --ignore=tests/test_zone.py tests/`
- Resultado V: PASS (302 passed em 1.97s)
- Resultado F: PASS (302 passed em 2.01s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `f9a7c3f6410d7e3a4bd78cb0ca20c150e003d11a`
- Commit F: ausente no grafo de V (cat-file exit 128).
"""
}

def main():
    docs_dir = Path("docs")
    for case_id, content in REPORTS.items():
        slot_num = case_id.split("-")[-1]
        report_file = docs_dir / f"MAIN_CASE_{slot_num}_AUDIT.md"
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(content.strip() + "\n")
        print(f"Updated {report_file}")

if __name__ == "__main__":
    main()
