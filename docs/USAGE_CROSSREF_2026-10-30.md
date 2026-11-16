# Cruzamento usage-events × harness (conta US$ 400)

**Export:** `usage-events-2026-10-30(1).csv` (ciclo Included **12 out – 12 nov 2026**)  
**Gerado:** 2026-10-30 · script `scripts/crossref_usage_events.py`

## Artefatos

| Arquivo | Conteúdo |
|---------|----------|
| `docs/data/usage_crossref_2026-10-30.csv` | 1 linha por job (241), janela `[started_at, finished_at]` ±2 min |
| `docs/data/usage_crossref_2026-10-30_summary.json` | Totais por cohort, overnights, tokens não atribuídos |
| `docs/data/usage_crossref_latest.{csv,json}` | Cópia “latest” do último run do script |

## Painel agregado (30/10, informado pelo pesquisador)

| Pool | Tokens | % cota |
|------|-------:|-------:|
| Cursor Models | 1,9B | 23,6% |
| Other Models | 194,4M | 62,3% |

Linhas de protocolo extend25/stratum nesta conta:

| Modelo (CSV) | Tokens | % cota | Pin harness |
|--------------|-------:|-------:|-------------|
| grok-4.7-medium | 208,5M | 6,4% | `grok-4.7` + medium |
| glm-5.2-high | 193,6M | 61,6% | `glm-5.2` + high |

**Fora do protocolo (mesmo ciclo):** `composer-2.5` (~1,36B no CSV), `grok-4.7-xhigh` (~290M), `grok-bot-*`, etc.

## Alinhamento temporal

- 1º evento CSV: **2026-10-12 13:21:53 UTC** (`composer-2.5`).
- 1º job Grok extend25: **2026-10-12 13:24:07 UTC** (`main-case-02-B-grok-r1`).

## Extend25 — harness vs CSV na janela do job

| Cohort | Jobs | Σ `service_total_tokens` | Σ CSV protocolo | Σ CSV composer na janela |
|--------|-----:|-------------------------:|----------------:|--------------------------:|
| grok_extend25 | 138 | 166,2M | 174,0M | 174,7M |
| glm_extend25 | 103 | 102,7M | 169,6M | 55,7M |

- **Grok:** `grok-4.7-medium` ≈ harness (+5%). Na mesma janela há **~volume similar de `composer-2.5`** (stack do agente → Cursor Models, não pin Grok).
- **GLM:** CSV `glm-5.2-high` **> harness** (~+65%). Usar **Δ% no painel por leva** para US$/unidade GLM; não assumir 1:1 com `service_total_tokens`.

## Overnights (tokens CSV dentro do log)

| Log | grok-medium | glm-high | composer | xhigh |
|-----|------------:|---------:|---------:|------:|
| `…20261027T100345` | 22,1M | 0 | 9,4M | 1,8M |
| `…20261028T011832` | 33,3M | 18,7M | 4,9M | 0 |
| `…20261029T003456` | 27,7M | 33,9M | 22,3M | 0 |
| `…20261029T153516` | 35,3M | 16,7M | 34,3M | **20,1M** |
| `…20261029T225639` | 26,1M | **52,8M** | 15,8M | 0,6M |

⚠️ **20M xhigh** na tarde 29/10 coincide com leva Grok — **não** é pin do harness; registrar como uso IDE/Chat fora do SDK.

## Tokens CSV **fora** de qualquer janela de job (top)

| Modelo | ~Tokens |
|--------|--------:|
| composer-2.5 | 1 126M |
| grok-4.7-xhigh | 214M |
| grok-bot-default | 83M |

## Regras para monografia / orçamento

1. **Custo atribuível ao extend25 (SDK):** linhas `grok-4.7-medium` e `glm-5.2-high` atribuídas no CSV por job (ou Δ% por overnight).
2. **Não misturar** com `composer-2.5` total nem `xhigh` na mesma conta.
3. **Recalcular:**  
   `.venv/bin/python scripts/crossref_usage_events.py /caminho/usage-events-*.csv`

## Estado do cohort (pós-overnight `…225639`, fim 07:01 30/10)

- Grok extend25: **138/300** unidades · **118** protocolo ok · **50** sucesso V/F  
- GLM extend25: **103/300** · **85** · **8**
