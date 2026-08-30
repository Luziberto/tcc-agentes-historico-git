# Relatório de Auditoria Offline: main-case-15 (dnspython)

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
