# Relatório de Auditoria Offline: main-case-10 (aiohttp)

- **ID do Caso:** `main-case-10`
- **Pacote / Repositório:** `aiohttp` (`https://github.com/aio-libs/aiohttp`)
- **Vulnerabilidade:** `CVE-2024-52303` / `GHSA-27mf-ghqm-j3j8`
- **Classificação CWE:** `CWE-772` (Missing Release of Resource after Effective Lifetime - Memory Leak)
- **Licença do Projeto:** Apache-2.0 (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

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
