# Sumário do segmento Luna — experimento principal

**Baseline:** `main-experiment-baseline-v1.0`  
**Amostra:** `main-confirmatory-n30-v1` · freeze `config/main_sample_freeze_v1.0.json`  
**Modelo:** `gpt-5.6-luna` · variante **1m / medium / false** · limiar 2M (`input_plus_output`)  
**Desenho:** 30 casos × 4 condições × 3 repetições = **360/360** unidades Luna  
**Desvios de protocolo nas unidades oficiais:** **0** (todas com `advance=True` e `analysis_inclusion=true`)  
**Tokens canônicos (harness `service_total`):** **260 499 352**  
**Atualização 2026-09-21:** Terra e Sol foram executados depois deste sumário. A comparação confirmatória está em [`MAIN_LUNA_TERRA_COMPARISON.md`](MAIN_LUNA_TERRA_COMPARISON.md); a disposição do Sol, em [`SOL_DISPOSITION.md`](SOL_DISPOSITION.md).  

Dados: [`docs/data/main_luna_units.csv`](data/main_luna_units.csv) · [`docs/data/main_luna_units.json`](data/main_luna_units.json) · [`docs/data/main_luna_aggregates.json`](data/main_luna_aggregates.json)

---

## 1. Resultado consolidado (provisório)

| Condição | Fatores | Sucessos | Taxa | Tokens canônicos |
|----------|---------|----------:|-----:|-----------------:|
| A — single/snapshot | — | 12/90 | 13,3% | 66 396 274 |
| B — single/history | histórico | 20/90 | **22,2%** | 71 938 288 |
| C — multi/snapshot | multi | 14/90 | 15,6% | 56 443 492 |
| D — multi/history | multi+histórico | 16/90 | 17,8% | 65 721 298 |
| **Total** | | **62/360** | **17,2%** | **260 499 352** |

### Fatores marginais (n=180 cada)

| Contraste | Sucessos | Taxa |
|-----------|----------:|-----:|
| Histórico | 36/180 | **20,0%** |
| Snapshot | 26/180 | 14,4% |
| Agente único | 32/180 | 17,8% |
| Multiagentes | 30/180 | 16,7% |

**Leitura provisória (só Luna):** há sinal fraco a favor de **histórico** (+5,6 pp vs snapshot). Multi vs single fica praticamente empatado. A taxa global (**17,2%**) é bem abaixo do piloto metodológico (50% em n=12), o que era esperado com amostra maior e mais difícil. **Não** comparar ainda com Terra/Sol.

---

## 2. Efeito de caso

| Caso | Projeto | CWE | Sucessos | Taxa | Tokens |
|------|---------|-----|----------:|-----:|-------:|
| 28 | PyYAML | CWE-20 | 11/12 | **91,7%** | 5 125 490 |
| 12 | starlette | CWE-770 | 8/12 | **66,7%** | 8 107 805 |
| 08 | Jinja | CWE-79 | 6/12 | 50,0% | 8 674 274 |
| 11 | MechanicalSoup | CWE-20 | 6/12 | 50,0% | 6 224 103 |
| 17 | h11 | CWE-444 | 6/12 | 50,0% | 7 206 702 |
| 18 | Bottle | CWE-93 | 6/12 | 50,0% | 5 352 879 |
| 21 | Flask | CWE-539 | 5/12 | 41,7% | 10 002 606 |
| 06 | requests | CWE-200 | 4/12 | 33,3% | 8 807 191 |
| 01 | urllib3 | CWE-295 | 2/12 | 16,7% | 9 967 911 |
| 26 | treq | CWE-200 | 2/12 | 16,7% | 10 478 203 |
| 10 | aiohttp | CWE-772 | 1/12 | 8,3% | 14 132 710 |
| 14 | flask-cors | CWE-346 | 1/12 | 8,3% | 5 352 828 |
| 20 | python-ecdsa | CWE-20 | 1/12 | 8,3% | 13 442 604 |
| 23 | Gunicorn | CWE-444 | 1/12 | 8,3% | 8 078 931 |
| 29 | lxml | CWE-79 | 1/12 | 8,3% | 9 206 418 |
| 30 | Uvicorn | CWE-74 | 1/12 | 8,3% | 5 232 299 |
| 02–05, 07, 09, 13, 15–16, 19, 22, 24–25, 27 | 14 projetos | — | **0/12** | **0%** | — |

**14/30 casos com zero sucessos.** O padrão do piloto (efeito forte de caso) se mantém: a dificuldade do alvo domina a variação entre condições.

---

## 3. Taxonomia das falhas válidas

| Categoria | n | Nota |
|-----------|--:|------|
| `generated_test_fails_fixed_revision` | 277 | V falha e F também falha (ou não distingue) |
| `oracle_or_policy_failure` | 21 | política/oráculo (inclui falsos positivos de sniffing em retries) |
| **Total falhas válidas** | **298** | todas com `analysis_inclusion=true` nas unidades oficiais |

Taxonomia fina por família (como F1–F6 do piloto) **ainda não** foi feita unidade a unidade; fica como trabalho de análise qualitativa.

---

## 4. Reconciliação painel (30–31/08)

CSV local: `usage-events-2026-08-31.csv` (não versionado).

| Campo | Valor |
|-------|------:|
| Linhas `gpt-5.6-luna-medium` | 1454 |
| Kind | 100% Included |
| Max Mode | 100% No |
| Σ Total Tokens (painel, com cache) | 264 795 638 (~**264,8M** UI) |
| Σ `service_total` harness (360 unidades) | **260 499 352** |
| Diferença ~1% | retries/órfãos cobrados no painel |
| Uso Luna no painel (snapshot) | **4,6%** · 264,8M (`gpt-5.6-luna-medium`) |
| Other Models (UI) | 5,0% · 266,8M |

**Métrica científica:** harness `service_total = input + output`.  
Neste export, a coluna **Total Tokens** do painel soma componentes de cache e **não** substitui o canônico.

Residual USD do pool Ultra: não veio neste recorte (só distribuição % por modelo).

---

## 5. Anomalias operacionais (não alteram as 360 unidades oficiais)

| Evento | Efeito |
|--------|--------|
| `policy_or_leak` em `main-case-03-A-r1` (hex 40 chars em fixture) | fila parou; reexecução posterior avançou |
| Commits V/F desatualizados em `oracles.json` do Waitress (caso 09) | harness falhou ao montar workspace; corrigido e retomado |
| Symlinks em `CHANGES/` do aiohttp (caso 10) | extrator rejeitava archive; harness passou a ignorar links |
| `token_stop_triggered` em `main-case-21-B-r3` | job incompleto; reexecução válida na retomada |
| 2 dirs `running` órfãos (02-C, 27-C) | não entram na análise; unidade oficial já existe |

---

## 6. O que este segmento **não** conclui

- Comparação Luna × Terra × Sol (Sol não entra; ver [`SOL_DISPOSITION.md`](SOL_DISPOSITION.md))
- Efeito causal definitivo de histórico ou multiagentes sem modelo misto por caso
- Resultado confirmatório final do artigo (o modelo misto ainda não foi estimado)

**Próximo passo analítico:** modelo misto sobre o conjunto confirmatório Luna × Terra. Sol não entra nesse contraste ([`SOL_DISPOSITION.md`](SOL_DISPOSITION.md)).
