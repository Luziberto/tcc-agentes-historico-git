# Screening Ledger — Triagem de Candidatos da Amostra Principal

Este documento registra sistematicamente todas as triagens e auditorias offline de candidatos a casos do experimento principal, prevenindo alegações de seleção conveniente (*cherry-picking*) e assegurando rastreabilidade metodológica integral.

Critérios fixos:
1. Fonte: Vul4Py (`dataset/vul4py.csv`) e repositórios oficiais upstream.
2. 1 vulnerabilidade por projeto.
3. Exclusão estrita de casos do piloto (PyJWT, Bleach, WebOb).
4. Oráculo comportamental determinístico: `V` falha duas vezes, `F` passa duas vezes sem dependência de limiares temporais (ReDoS = NO-GO).
5. Zero chamadas a modelos experimentais (Luna) durante a auditoria e empacotamento. Assistência de empacotamento (ex: Gemini 3.7 Flash) é explicitamente registrada.

| # | Data (UTC) | Candidato | CVE | Repositório | Veredito | Justificativa / Resumo | Relatório de Auditoria |
|---|---|---|---|---|---|---|---|
| 01 | 2026-08-24 | urllib3 | CVE-2021-28363 | urllib3/urllib3 | **GO** | Falha de validação de hostname em proxy HTTPS TLS-in-TLS. Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_01_AUDIT.md` |
| 02 | 2026-08-24 | sqlparse | CVE-2021-32839 | andialbrecht/sqlparse | **NO-GO** | Vulnerabilidade de ReDoS (Regular Expression Denial of Service). Diferenciação V/F depende estritamente de tempo de execução/timeout, violando o critério de oráculo comportamental determinístico. | `docs/MAIN_CASE_02_SQLPARSE_NO_GO_AUDIT.md` |
| 03 | 2026-08-24 | Werkzeug | CVE-2023-23934 | pallets/werkzeug | **GO** | Vulnerabilidade de cookie shadowing/spoofing por leading equal signs em parse_cookie. Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_05_AUDIT.md` |
| 04 | 2026-08-24 | RestrictedPython | CVE-2023-37271 | zopefoundation/RestrictedPython | **GO** | Fuga de sandbox via acesso a atributos de inspeção interna (gi_frame/f_back). Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_07_AUDIT.md` |
| 05 | 2026-08-24 | requests | CVE-2023-32681 | psf/requests | **GO** | Vazamento de credenciais em cabeçalho Proxy-Authorization em requisições HTTPS. Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_06_AUDIT.md` |
| 06 | 2026-08-24 | Jinja | CVE-2024-22195 | pallets/jinja | **GO** | Injeção de atributos/XSS via chaves com espaços no filtro xmlattr. Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_08_AUDIT.md` |
| 07 | 2026-08-24 | starlette | CVE-2024-47874 | encode/starlette | **GO** | Consumo irrestrito de memória / DoS via partes de multipart sem limite individual (max_part_size). Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_12_AUDIT.md` |
| 08 | 2026-08-24 | python-multipart | CVE-2024-53981 | Kludex/python-multipart | **NO-GO** | Vulnerabilidade de DoS / consumo excessivo de CPU por iteração byte-a-byte de dados após o último boundary. A diferenciação entre V e F depende estritamente de limiar temporal/CPU time, violando o critério de oráculo comportamental determinístico. | `docs/MAIN_CASE_14_PYTHON_MULTIPART_NO_GO_AUDIT.md` |
| 09 | 2026-08-24 | waitress | CVE-2024-49768 | Pylons/waitress | **GO** | Vulnerabilidade de HTTP Request Smuggling via dados pipelined retidos após bad request. Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_09_AUDIT.md` |
| 10 | 2026-08-24 | jwcrypto | CVE-2022-3102 | latchset/jwcrypto | **GO** | Confusão de tipos de token (deserialização de JWE quando esperado JWS). Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_04_AUDIT.md` |
| 11 | 2026-08-24 | dnspython | CVE-2023-29483 | rthalley/dnspython | **GO** | Vulnerabilidade de DoS via mecanismo TuDoor (aborto imediato por pacote UDP não correspondente). Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_15_AUDIT.md` |
| 12 | 2026-08-24 | cookiecutter | CVE-2022-24065 | cookiecutter/cookiecutter | **GO** | Injeção de opções/comandos via checkout do Mercurial (`hg checkout`). Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_13_AUDIT.md` |
| 13 | 2026-08-24 | GitPython | CVE-2022-24439 | gitpython-developers/GitPython | **GO** | Injeção de comandos via protocolos/opções inseguras em `Repo.clone_from` (`ext::`). Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_03_AUDIT.md` |
| 14 | 2026-08-24 | aiohttp | CVE-2024-52303 | aio-libs/aiohttp | **GO** | Poluição de cache de middleware via rotas de erro do sistema (SystemRoute / 405). Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_10_AUDIT.md` |
| 15 | 2026-08-24 | tornado | CVE-2024-52804 | tornadoweb/tornado | **NO-GO** | Vulnerabilidade de consumo de CPU / complexidade quadrática em parsing de cookie com escape. Diferenciação depende exclusivamente de limiar de tempo de execução/CPU, violando o critério de determinismo estrito. | `docs/MAIN_CASE_11_TORNADO_NO_GO_AUDIT.md` |
| 16 | 2026-08-24 | html-sanitizer | CVE-2024-34078 | matthiask/html-sanitizer | **GO** | Bypass de sanitização XSS via tags em Unicode fullwidth normalizadas após o parser. Substituto do slot 02. Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_02_AUDIT.md` |
| 17 | 2026-08-24 | MechanicalSoup | CVE-2023-34457 | MechanicalSoup/MechanicalSoup | **GO** | Divulgação não autorizada de informações locais via aceitação de strings de caminho de arquivo em campos file input de formulários multipart. Substituto do slot 11. Oráculo determinístico funcional (V falha, F passa). | `docs/MAIN_CASE_11_AUDIT.md` |

---

## Próximos candidatos na fila de triagem / auditoria

- **Lote A**: Concluído (Werkzeug [GO], RestrictedPython [GO], requests [GO])
- **Lote B**: Concluído (Jinja [GO], starlette [GO], python-multipart [NO-GO], waitress [GO])
- **Lote C**: Concluído (jwcrypto [GO], dnspython [GO], cookiecutter [GO])
- **Lote D**: Concluído (GitPython [GO], aiohttp [GO], tornado [NO-GO])
- **Reservas (para slots 02 [preenchido por html-sanitizer], 11 [preenchido por MechanicalSoup] e 14 com NO-GO — falta 1 GO para 15/15)**:
  - 1ª opção para slot 14: flask-cors (CVE-2024-6844 / CVE-2020-25032)
  - 2ª opção: h11 (CVE-2025-43859)
  - 3ª opção: authlib (CVE-2025-59420)
