# Relatório de Auditoria Offline: main-case-07 (RestrictedPython)

- **ID do Caso:** `main-case-07`
- **Pacote / Repositório:** `RestrictedPython` (`https://github.com/zopefoundation/RestrictedPython`)
- **Vulnerabilidade:** `CVE-2023-37271` / `GHSA-xrxm-mvw7-523c`
- **Classificação CWE:** `CWE-913` (Improper Control of Dynamically-Managed Code Resources)
- **Licença do Projeto:** ZPL-2.1 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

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
