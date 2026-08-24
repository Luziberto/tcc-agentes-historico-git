# Relatório de Auditoria Offline: main-case-06 (requests)

- **ID do Caso:** `main-case-06`
- **Pacote / Repositório:** `requests` (`https://github.com/psf/requests`)
- **Vulnerabilidade:** `CVE-2023-32681` / `GHSA-j8r2-6x86-q33q`
- **Classificação CWE:** `CWE-200` (Exposure of Sensitive Information to an Unauthorized Actor)
- **Licença do Projeto:** Apache-2.0 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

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
