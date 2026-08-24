# Shortlist offline — 15 casos da amostra principal

**Status:** 15/15 pacotes GO (`main-case-01` urllib3, `main-case-02` html-sanitizer, `main-case-03` GitPython, `main-case-04` jwcrypto, `main-case-05` Werkzeug, `main-case-06` requests, `main-case-07` RestrictedPython, `main-case-08` Jinja, `main-case-09` waitress, `main-case-10` aiohttp, `main-case-11` MechanicalSoup, `main-case-12` starlette, `main-case-13` cookiecutter, `main-case-14` flask-cors, `main-case-15` dnspython). Amostra **não** congelada. Sem Luna. Sem tag `main-experiment-baseline-v1.0`.  
**Fonte:** Vul4Py `dataset/vul4py.csv` (https://github.com/tabudz/vul4py).  
**Regra:** 1 vulnerabilidade por projeto; excluir PyJWT, Bleach e WebOb (id, pacote, CVE, GHSA).

## Bloqueados (piloto)

| Pacote | CVE | GHSA | Caso piloto |
|--------|-----|------|-------------|
| PyJWT | CVE-2022-29217 | GHSA-ffqj-6fqr-9h24 | real-case-01 |
| PyJWT | CVE-2024-53861 | — | também bloqueado |
| Bleach | CVE-2018-7753, CVE-2020-6802, CVE-2021-23980 | GHSA-m9mq-p2f9-cfqv | real-case-02 |
| WebOb | CVE-2024-42353 | GHSA-mg3v-6m49-jhp3 | real-case-03 |

As 12 unidades metodológicas **não** entram nas 180.

## Shortlist (15 projetos distintos)

Todos os 15 slots atingiram status **GO** com oráculos comportamentais determinísticos, empacotamento Docker isolado e suítes funcionais validadas. Três auditorias NO-GO documentadas preservadas (`sqlparse`, `tornado`, `python-multipart`). Amostra aguarda revisão e congelamento pré-experimental.

| Slot | Projeto | CVE | Repo | Fix (Vul4Py) | Status |
|---|---|---|---|---|---|
| 01 | urllib3 | CVE-2021-28363 | urllib3/urllib3 | `8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0` | **GO** (`docs/MAIN_CASE_01_AUDIT.md`) |
| 02 | html-sanitizer (subst. sqlparse) | CVE-2024-34078 | matthiask/html-sanitizer | `48db42fc5143d0140c32d929c46b802f96913550` | **GO** (`docs/MAIN_CASE_02_AUDIT.md`) |
| 03 | GitPython | CVE-2022-24439 | gitpython-developers/GitPython | `2625ed9fc074091c531c27ffcba7902771130261` | **GO** (`docs/MAIN_CASE_03_AUDIT.md`) |
| 04 | jwcrypto | CVE-2022-3102 | latchset/jwcrypto | `f4e912f83cb578e2cd47f8a9398bf15f680bf558` | **GO** (`docs/MAIN_CASE_04_AUDIT.md`) |
| 05 | Werkzeug | CVE-2023-23934 | pallets/werkzeug | `cf275f42acad1b5950c50ffe8ef58fe62cdce028` | **GO** (`docs/MAIN_CASE_05_AUDIT.md`) |
| 06 | requests | CVE-2023-32681 | psf/requests | `74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5` | **GO** (`docs/MAIN_CASE_06_AUDIT.md`) |
| 07 | RestrictedPython | CVE-2023-37271 | zopefoundation/RestrictedPython | `c8eca66ae49081f094c3d72095ef531` | **GO** (`docs/MAIN_CASE_07_AUDIT.md`) |
| 08 | Jinja | CVE-2024-22195 | pallets/jinja | `716795349a41d4983a9a4771f7d883c96ea17be7` | **GO** (`docs/MAIN_CASE_08_AUDIT.md`) |
| 09 | waitress | CVE-2024-49768 | Pylons/waitress | `cba1570535e9f85c184e9c5db2cf47cf5a8406f3` | **GO** (`docs/MAIN_CASE_09_AUDIT.md`) |
| 10 | aiohttp | CVE-2024-52303 | aio-libs/aiohttp | `bc15db61615079d1b6327ba42c682f758fa96936` | **GO** (`docs/MAIN_CASE_10_AUDIT.md`) |
| 11 | MechanicalSoup (subst. tornado) | CVE-2023-34457 | MechanicalSoup/MechanicalSoup | `d57c4a269bba3b9a0c5bfa20292955b849006d9e` | **GO** (`docs/MAIN_CASE_11_AUDIT.md`) |
| 12 | starlette | CVE-2024-47874 | encode/starlette | `fd038f3070c302bff17ef7d173dbb0b007617733` | **GO** (`docs/MAIN_CASE_12_AUDIT.md`) |
| 13 | cookiecutter | CVE-2022-24065 | cookiecutter/cookiecutter | `fdffddb31fd2b46344dfa317531ff155e7999f77` | **GO** (`docs/MAIN_CASE_13_AUDIT.md`) |
| 14 | flask-cors (subst. python-multipart) | CVE-2024-6844 | corydolphin/flask-cors | `35d875319621bd129a38b2b823abf4a2f6cda536` | **GO** (`docs/MAIN_CASE_14_AUDIT.md`) |
| 15 | dnspython | CVE-2023-29483 | rthalley/dnspython | `f66e25b5f549acf66d1fb6ead13eb3cff7d09af3` | **GO** (`docs/MAIN_CASE_15_AUDIT.md`) |

Reservas se algum slot falhar na auditoria (mesmo projeto não duplicar na amostra):

| Projeto | CVE | Nota |
|---------|-----|------|
| html-sanitizer | CVE-2024-34078 | sanitização ≠ Bleach |
| MechanicalSoup | CVE-2023-34457 | |
| flask-cors | CVE-2024-6844 | |
| h11 | CVE-2025-43859 | |
| authlib | CVE-2025-59420 | crypto, ≠ PyJWT |

Não usar picklescan em massa (7 instâncias Vul4Py) na amostra principal.

## Critério de auditoria (offline, 0 Luna)

Por caso, copiar o protocolo de `docs/REAL_CASE_01_AUDIT.md`:

1. Clonar oficial; `V = F^1` (ou documentar se o fix não for filho único).
2. Oráculo comportamental privado: V falha ×2, F passa ×2; sem CVE/hash/rede.
3. Suite funcional do projeto sob os mesmos limites Docker do piloto.
4. Snapshot sem `.git`; histórico truncado em V; F irresolvível.
5. Imagens V/F, hashes de pacote e `PACKAGE_HASH.json`.
6. `semantic_case_verdict=GO` **e** `experimental_freeze_readiness=GO`.

Só depois dos 15 GO: conversar com o orientador, congelar hashes/ordem/teto (`global_canonical_token_budget_frozen`), então tag `main-experiment-baseline-v1.0`. Ultra só nesse dia ou 24h antes do bloco de 12 jobs.

## Ordem de trabalho sugerida

1. Werkzeug e RestrictedPython (já na reserva do freeze metodológico).
2. urllib3, requests, sqlparse (bibliotecas pequenas, oráculo local típico).
3. Jinja, starlette, waitress, tornado, aiohttp.
4. GitPython, cookiecutter, python-multipart, jwcrypto, dnspython.
