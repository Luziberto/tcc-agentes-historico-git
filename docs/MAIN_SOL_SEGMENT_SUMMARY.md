# Sumário do Sol — original e Extensão 1

**Baseline:** `main-experiment-baseline-v1.0`  
**Emenda:** `sol-extension-amendment-v1.0`  
**Modelo:** `gpt-5.6-sol` · **1m / medium / false**  
**Sol original:** `sol_segment_completed` em 2026-09-21T02:13:50-03 · 60/60 advance  
**Extensão 1:** `sol_extension_ext1_completed` em 2026-09-21T07:39:52-03 · 60/60 advance  
**Extensão 2:** não executada  
**Papel na análise:** observação limitada. `confirmatory_inclusion=false` nas 120.

Dados: [`docs/data/main_sol_units.csv`](data/main_sol_units.csv) · [`docs/data/main_sol_units.json`](data/main_sol_units.json) · [`docs/data/main_sol_aggregates.json`](data/main_sol_aggregates.json)  
Decisão: [`SOL_DISPOSITION.md`](SOL_DISPOSITION.md)

Cohort vem do agregador: `unit_id` na fila 780 → `original`; `unit_id` na Extensão 1 → `extension`. Records novos já gravaram `cohort` na criação; nenhum divergiu do agregador.

---

## 1. Fechamento de protocolo

| Bloco | Oficiais | Protocolo completo | Sucessos nesse subconjunto | Tokens |
|-------|---------:|-------------------:|---------------------------:|-------:|
| Original | 60 | 7 | 0 | 11 829 073 |
| Extensão 1 | 60 | 15 | 0 | 14 129 536 |
| **Total** | **120** | **22** | **0** | **25 958 609** |

As 22 unidades completas são todas `valid_failure`: 18 `oracle_or_policy_failure` e 4 `generated_test_fails_fixed_revision`.

---

## 2. Por caso

| Caso | Bloco | Projeto | Completas | Incompletas |
|------|-------|---------|----------:|------------:|
| 01 | original | urllib3 | 4 | 8 |
| 22 | original | Django | 1 | 11 |
| 23 | original | Gunicorn | 0 | 12 |
| 25 | original | python-jose | 2 | 10 |
| 28 | original | PyYAML | 0 | 12 |
| 02 | ext1 | html-sanitizer | 10 | 2 |
| 04 | ext1 | jwcrypto | 0 | 12 |
| 06 | ext1 | requests | 5 | 7 |
| 07 | ext1 | RestrictedPython | 0 | 12 |
| 09 | ext1 | waitress | 0 | 12 |

Casos sem nenhuma unidade completa: **04, 07, 09, 23 e 28**.

---

## 3. As 98 incompletas

| Grupo | n |
|-------|--:|
| Sem arquivo de teste (`no_test_generated`) | 73 |
| Com teste, oráculo executado, fase em erro | 25 |
| Fases em erro com relatório não vazio | 0 |
| Fases em erro com mensagem | 1 |

Padrões mais frequentes de status das quatro fases: `error|finished|error|error` (28), `finished|finished|error|error` (22), `finished|finished|finished|error` (12), `error|finished|finished|finished` (11).

Nenhuma dessas 98 entra em `observation_inclusion`. A causa das fases em erro está em [`SOL_FAILURE_RCA.md`](SOL_FAILURE_RCA.md).
