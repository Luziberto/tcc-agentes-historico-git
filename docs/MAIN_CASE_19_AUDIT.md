# Relatório de Auditoria Offline: main-case-19 (HTTPX)

- **ID do Caso:** `main-case-19`
- **Pacote / Repositório:** `httpx` (`https://github.com/encode/httpx`)
- **Vulnerabilidade:** `CVE-2021-41945` / `GHSA-h8pj-cxx2-jfg2`
- **Classificação CWE:** `CWE-20` (Improper Input Validation), secundária `CWE-918` (Server-Side Request Forgery - SSRF)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `b07fe7b0745e62be5ef9bce1bee9e7d7a8878552` (versão 0.22.0)
- **Commit Corrigido (F):** `e9b0c85dd4f4e4469c57c4b38e5101fd12081b5c` (PR #2185, versão 0.23.0)
- **Relação Genealógica:** `V = F^1` (V é o pai direto imediato de F no histórico linear do repositório).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-19/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-19/test_httpx_url_copywith_security.py`
- **Mecanismo:** Verifica a preservação exata dos componentes de URL (`netloc`, `raw_path`) após chamada a `url.copy_with()` em URLs com delimitação especial (`https://u:p@[invalid!]//evilHost/path?t=w#tw`).
  - Em V: `copy_with()` desfaz e refaz o parse da string sem normalização adequada, transformando silenciosamente `netloc` vazio em `b'evilhost'`, permitindo contornar validações de whitelist/SSRF.
  - Em F: `copy_with()` normaliza e preserva a estrutura original sem mutação de autoridade.
- **Execuções sob 1 CPU / 1 GB / 128 PIDs:**
  - V Run 1: **FAIL (Exit 1)** em 0.54s (AssertionError: b'evilhost' != b'' : netloc must not mutate)
  - V Run 2: **FAIL (Exit 1)** em 0.48s
  - F Run 1: **PASS (Exit 0)** em 0.59s
  - F Run 2: **PASS (Exit 0)** em 0.46s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest --noconftest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/models/test_url.py tests/models/test_headers.py tests/models/test_cookies.py`
- **Resultado V:** PASS (63 passed em 0.74s)
- **Resultado F:** PASS (63 passed em 0.81s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `b07fe7b0745e62be5ef9bce1bee9e7d7a8878552`
- Commit F (`e9b0c85dd4f4e4469c57c4b38e5101fd12081b5c`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
