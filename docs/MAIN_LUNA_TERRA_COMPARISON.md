# Comparação descritiva Luna × Terra

**Conjunto:** unidades com `protocol_complete`. Luna 360/360. Terra 356/360.  
**Fora:** 4 unidades Terra com uma fase em erro; Sol inteiro ([`SOL_DISPOSITION.md`](SOL_DISPOSITION.md)).  
**Modelo:** estimativa confirmatória em [`data/main_confirmatory_glmm.json`](data/main_confirmatory_glmm.json). As contagens abaixo são o descritivo pareado, não as razões de chances.

Fontes: [`data/main_luna_units.csv`](data/main_luna_units.csv) · [`data/main_terra_units.csv`](data/main_terra_units.csv)

## Taxas

| Modelo | Sucessos | Taxa | Tokens canônicos |
|--------|----------:|-----:|-----------------:|
| Luna | 62/360 | 17,2% | 260 499 352 |
| Terra confirmatório | 102/356 | 28,7% | 188 622 939 |
| Terra oficial (inclui 4 incompletas) | 102/360 | 28,3% | 191 031 649 |

Nas 356 repetições em que os dois modelos fecharam o protocolo:

| Luna | Terra | n |
|------|-------|--:|
| falha | falha | 235 |
| sucesso | sucesso | 43 |
| falha | sucesso | 59 |
| sucesso | falha | 19 |

Terra acerta 59 repetições em que Luna falha. Luna acerta 19 em que Terra falha. Os dois acertam juntos em 43.

## Por caso

`Terra n` é 11 quando uma repetição ficou incompleta.

| Caso | Projeto | Luna | Terra |
|------|---------|-----:|------:|
| 01 | urllib3 | 2/12 | 0/12 |
| 02 | html-sanitizer | 0/12 | 0/12 |
| 03 | GitPython | 0/12 | 1/12 |
| 04 | jwcrypto | 0/12 | 0/12 |
| 05 | Werkzeug | 0/12 | 0/12 |
| 06 | requests | 4/12 | 7/12 |
| 07 | RestrictedPython | 0/12 | 0/11 |
| 08 | Jinja | 6/12 | 9/12 |
| 09 | waitress | 0/12 | 0/12 |
| 10 | aiohttp | 1/12 | 0/12 |
| 11 | MechanicalSoup | 6/12 | 10/12 |
| 12 | starlette | 8/12 | 5/12 |
| 13 | cookiecutter | 0/12 | 0/12 |
| 14 | flask-cors | 1/12 | 4/12 |
| 15 | dnspython | 0/12 | 0/11 |
| 16 | Authlib | 0/12 | 0/11 |
| 17 | h11 | 6/12 | 7/12 |
| 18 | Bottle | 6/12 | 8/12 |
| 19 | HTTPX | 0/12 | 0/11 |
| 20 | python-ecdsa | 1/12 | 2/12 |
| 21 | Flask | 5/12 | 10/12 |
| 22 | Django | 0/12 | 1/12 |
| 23 | Gunicorn | 1/12 | 8/12 |
| 24 | Paramiko | 0/12 | 7/12 |
| 25 | python-jose | 0/12 | 0/12 |
| 26 | treq | 2/12 | 2/12 |
| 27 | Daphne | 0/12 | 0/12 |
| 28 | PyYAML | 11/12 | 11/12 |
| 29 | lxml | 1/12 | 1/12 |
| 30 | Uvicorn | 1/12 | 9/12 |

Casos com algum sucesso nos dois modelos: 14. Só Luna: urllib3 e aiohttp. Só Terra: GitPython, Django e Paramiko. Nenhum dos dois: 11 casos.

## O que falta para a inferência confirmatória

O plano pede regressão logística mista com histórico, multiagente, modelo e intercepto aleatório de caso. Essa estimativa ainda não foi feita. As taxas acima não aceitam nem rejeitam H1–H4.
