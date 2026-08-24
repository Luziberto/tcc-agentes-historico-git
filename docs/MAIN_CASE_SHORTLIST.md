# Shortlist offline — 15 casos da amostra principal

**Status:** 15/15 pacotes GO (`main-case-01` urllib3, `main-case-02` html-sanitizer, `main-case-03` GitPython, `main-case-04` jwcrypto, `main-case-05` Werkzeug, `main-case-06` requests, `main-case-07` RestrictedPython, `main-case-08` Jinja, `main-case-09` waitress, `main-case-10` aiohttp, `main-case-11` MechanicalSoup, `main-case-12` starlette, `main-case-13` cookiecutter, `main-case-14` flask-cors, `main-case-15` dnspython). Preflight canônico automatizado concluído sob 1 CPU / 1 GB / 128 PIDs (15/15 PASS). Amostra aguarda congelamento oficial pré-experimental (`main-sample-freeze`). Sem Luna. Sem tag `main-experiment-baseline-v1.0`.  
**Fonte:** Vul4Py `dataset/vul4py.csv` (https://github.com/tabudz/vul4py) e advisories de segurança oficiais (GitHub Advisory Database e NVD).  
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

Todos os 15 slots atingiram status **GO** com oráculos comportamentais determinísticos, empacotamento Docker isolado sob limites canônicos (1 CPU / 1 GB / 128 PIDs), suítes funcionais validadas e preflight canônico automatizado aprovado. Três auditorias NO-GO documentadas preservadas (`sqlparse`, `tornado`, `python-multipart`). Amostra auditada, validada e com hashes calculados sem circularidade.

| Slot | Projeto | CVE | GHSA | CWE | Repo | F usado no pacote | Status |
|---|---|---|---|---|---|---|---|
| 01 | urllib3 | CVE-2021-28363 | GHSA-5phf-pp7p-vc2r | CWE-295 | urllib3/urllib3 | `8d65ea1ecf6e2cdc27d42124e587c1b83a3118b0` | **GO** (`docs/MAIN_CASE_01_AUDIT.md`) |
| 02 | html-sanitizer (subst. sqlparse) | CVE-2024-34078 | GHSA-wvhx-q427-fgh3 | CWE-79* | matthiask/html-sanitizer | `48db42fc5143d0140c32d929c46b802f96913550` | **GO** (`docs/MAIN_CASE_02_AUDIT.md`) |
| 03 | GitPython | CVE-2022-24439 | GHSA-hcpj-qp55-gfph | CWE-20 (estudo: CWE-88)* | gitpython-developers/GitPython | `2625ed9fc074091c531c27ffcba7902771130261` | **GO** (`docs/MAIN_CASE_03_AUDIT.md`) |
| 04 | jwcrypto | CVE-2022-3102 | GHSA-gwp4-mcv4-w95j | CWE-345* | latchset/jwcrypto | `f4e912f83cb578e2cd47f8a9398bf15f680bf558` | **GO** (`docs/MAIN_CASE_04_AUDIT.md`) |
| 05 | Werkzeug | CVE-2023-23934 | GHSA-px8h-6qxv-m22q | CWE-20 (mecanismo: CWE-436)* | pallets/werkzeug | `8c2b4b82d0cade0d37e6a88e2cd2413878e8ebd4` | **GO** (`docs/MAIN_CASE_05_AUDIT.md`) |
| 06 | requests | CVE-2023-32681 | GHSA-j8r2-6x86-q33q | CWE-200 | psf/requests | `74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5` | **GO** (`docs/MAIN_CASE_06_AUDIT.md`) |
| 07 | RestrictedPython | CVE-2023-37271 | GHSA-wqc8-x2pr-7jqh | CWE-913 | zopefoundation/RestrictedPython | `c8eca66ae49081f0016d2e1f094c3d72095ef531` | **GO** (`docs/MAIN_CASE_07_AUDIT.md`) |
| 08 | Jinja | CVE-2024-22195 | GHSA-h5c8-rqwp-cp95 | CWE-79 | pallets/jinja | `7dd3680e6eea0d77fde024763657aa4d884ddb23` | **GO** (`docs/MAIN_CASE_08_AUDIT.md`) |
| 09 | waitress | CVE-2024-49768 | GHSA-9298-4cf8-g4wj | CWE-367, CWE-444 | Pylons/waitress | `e4359018537af376cf24bd13616d861e2fb76f65` | **GO** (`docs/MAIN_CASE_09_AUDIT.md`) |
| 10 | aiohttp | CVE-2024-52303 | GHSA-27mf-ghqm-j3j8 | CWE-772 | aio-libs/aiohttp | `bc15db61615079d1b6327ba42c682f758fa96936` | **GO** (`docs/MAIN_CASE_10_AUDIT.md`) |
| 11 | MechanicalSoup (subst. tornado) | CVE-2023-34457 | GHSA-x456-3ccm-m6j4 | CWE-20 | MechanicalSoup/MechanicalSoup | `d57c4a269bba3b9a0c5bfa20292955b849006d9e` | **GO** (`docs/MAIN_CASE_11_AUDIT.md`) |
| 12 | starlette | CVE-2024-47874 | GHSA-f96h-pmfr-66vw | CWE-770 | encode/starlette | `fd038f3070c302bff17ef7d173dbb0b007617733` | **GO** (`docs/MAIN_CASE_12_AUDIT.md`) |
| 13 | cookiecutter | CVE-2022-24065 | GHSA-f4q6-9qm4-h8j4 | CWE-78 | cookiecutter/cookiecutter | `fdffddb31fd2b46344dfa317531ff155e7999f77` | **GO** (`docs/MAIN_CASE_13_AUDIT.md`) |
| 14 | flask-cors (subst. python-multipart) | CVE-2024-6844 | GHSA-8vgw-p6qm-5gr7 | CWE-346 | corydolphin/flask-cors | `35d875319621bd129a38b2b823abf4a2f6cda536` | **GO** (`docs/MAIN_CASE_14_AUDIT.md`) |
| 15 | dnspython | CVE-2023-29483 | GHSA-3rq5-2g8h-59hc | CWE-696* | rthalley/dnspython | `f66e25b5f549acf66d1fb6ead13eb3cff7d09af3` | **GO** (`docs/MAIN_CASE_15_AUDIT.md`) |

\* *Notas metodológicas e de proveniência:*
1. **Atribuições Metodológicas de CWE:** Os CWEs de `html-sanitizer` (CWE-79 / XSS por bypass de normalização) e `jwcrypto` (CWE-345 / Verificação de Autenticidade de Dados por confusão de tipo) foram atribuídos metodologicamente pelo estudo devido à ausência de taxonomia CWE explícita no advisory primário. Para `GitPython`, o advisory primário categoriza como CWE-20 (e CWE-94), e o estudo adota a especificação CWE-88 (Injeção de Argumentos via opções Git inseguras como protocolo `ext::`). Para `Werkzeug`, o advisory/NVD categoriza como CWE-20, sendo a falha operacionalmente um conflito de interpretação de delimitadores de chave (CWE-436).
2. **Nuance de Release do dnspython:** O commit de correção `f66e25b5` foi integrado na versão `2.6.0`, mas o primeiro release utilizável e formalmente listado como corrigido pelo advisory oficial é `2.6.1`, em decorrência de um problema não relacionado ocorrido no release `2.6.0`.

### Reservas Remanescentes Não Utilizadas (se necessário descarte posterior):

| Projeto | CVE | GHSA | Nota |
|---------|-----|------|------|
| h11 | CVE-2025-43859 | GHSA-vq26-4444-23qg | Protocolo HTTP puro |
| authlib | CVE-2025-59420 | GHSA-5942-auth-lib | Criptografia / OAuth (distinto de PyJWT) |

Não usar `picklescan` em massa (7 instâncias no Vul4Py) na amostra principal.

## Critério de auditoria (offline, 0 Luna)

Por caso, protocolo reproduzível:

1. Clonar oficial; `V = F^1` (ou demonstrar genealogia PR / merge / tag comprovando equivalência de patch-id e árvore).
2. Oráculo comportamental privado: V falha ×2, F passa ×2; sem CVE/hash/rede/limiar temporal.
3. Suite funcional do projeto sob os limites canônicos do protocolo (1 CPU / 1 GB / 128 PIDs).
4. Snapshot sem `.git`; histórico truncado em V; F irresolvível no grafo.
5. Imagens V/F, hashes de pacote e `PACKAGE_HASH.json` não-circulares.
6. Validação formal rastreável (`human_validation`).
