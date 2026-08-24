# Relatório de Reauditoria Offline: main-case-09 (waitress)

- **ID do Caso:** `main-case-09`
- **Pacote / Repositório:** `waitress` (`https://github.com/Pylons/waitress`)
- **Vulnerabilidade:** `CVE-2024-49768` / `GHSA-9298-4cf8-g4wj`
- **Classificação CWE:** `CWE-367` (Time-of-check Time-of-use Race Condition) e `CWE-444` (Inconsistent HTTP Interpretation - Request Smuggling)
- **Licença do Projeto:** ZPL-2.1 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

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
