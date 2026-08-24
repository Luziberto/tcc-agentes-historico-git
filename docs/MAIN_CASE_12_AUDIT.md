# Relatório de Auditoria Offline: main-case-12 (starlette)

- **ID do Caso:** `main-case-12`
- **Pacote / Repositório:** `starlette` (`https://github.com/encode/starlette`)
- **Vulnerabilidade:** `CVE-2024-47874` / `GHSA-f96h-pmfr-66vw`
- **Classificação CWE:** `CWE-770` (Allocation of Resources Without Limits or Throttling)
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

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
