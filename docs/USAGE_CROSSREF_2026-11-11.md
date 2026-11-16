# Cruzamento usage-events × harness (ciclo 12 out – 12 nov 2026)

**Export:** `usage-events-2026-11-11(1).csv` (Included, 19 857 linhas, **13 out 04:55 UTC – 11 nov 17:28 UTC**)  
**Painel colado em 11 nov 2026:** Cursor Models **4,4B / 72,0%** · Other Models **485,8M / 100,0%**  
**Gerado:** 2026-11-11 · script `scripts/crossref_usage_events.py` (só `Kind=Included`)  
**Conferência independente:** segunda soma do CSV e das janelas `[started_at, finished_at]` ±2 min. Os totais de `grok-4.7-medium` e `glm-5.2-high` bateram nas duas passagens.

O export **não cobre 12 out**. Essa fatia está no export de 30 out e entra só como ajuste, uma vez.

## Artefatos

| Arquivo | Conteúdo |
|---------|----------|
| `docs/data/usage_crossref_2026-11-11.csv` | 1 linha por job extend25 (459) |
| `docs/data/usage_crossref_2026-11-11_summary.json` | Totais por cohort e exclusão manual |
| `docs/data/usage_crossref_latest.{csv,json}` | Cópia deste run |

## Painel × CSV — identidade

| Linha | CSV Included | Ajuste | Soma | Painel | Resíduo |
|-------|-------------:|-------:|-----:|-------:|--------:|
| `grok-4.7-medium` | 480 993 720 | +6 140 952 (12 out) | 487 134 672 | 486,7M | +435k (0,09%) |
| `glm-5.2-high` | 253 324 667 | +6 171 029 (12 out) +16 980 566 (`Kind=Free`, 11 nov) | 276 476 262 | 276,5M | −24k (0,01%) |

O 12 out de Grok é o `service_total` do `main-case-02` (6 140 952), ausente neste export. O 12 out de GLM é a soma bruta do export antigo nesse dia.

`Qwen3.8-27B-Yes-Man-uncensored` **175,6M** está em `Kind=User API Key` e no painel com **0%**. Fora da cota Included e fora do protocolo.

`grok-bot-default` soma 763M no CSV e 5M no painel. Não entra no protocolo. Não usar o bruto do CSV contra essa linha.

## Extend25 — harness × CSV Included na janela do job

Fonte científica do job: `service_total_tokens`. O Total do CSV inclui cache read.

| Cohort | Jobs | Harness | CSV do pin na janela | CSV / harness |
|--------|-----:|--------:|---------------------:|--------------:|
| grok_extend25, até 30 out 14:49 UTC | 138 | 166 188 146 | 168 048 727 + 6 140 952 (12 out) = 174 189 679 | **1,05** |
| grok_extend25, depois disso | 162 | 199 074 546 | 278 576 640 | **1,40** |
| grok_extend25, total | **300** | **365 262 692** | **452 766 319** | **1,24** |
| glm_extend25, até 30 out 14:49 UTC | 103 | 102 703 399 | 162 939 127 + 6 171 029 (12 out) = 169 110 156 | **1,65** |
| glm_extend25, depois disso | 56 | 45 101 723 | 65 890 699 | **1,46** |
| glm_extend25, total | **159** | **147 805 122** | **235 000 855** | **1,59** |

O cruzamento de 30 out tinha 169,58M de `glm-5.2-high` nas janelas. A recomposição (janelas deste export + 12 out) dá 169,11M. Diferença de 0,47M.

Fora da janela de qualquer job extend25, e estável desde 30 out: `grok-4.7-medium` **33 969 093** e `glm-5.2-high` **24 494 841**. Não são os testes novos.

## O que não entra no pin

| Item | Tokens | Tratamento |
|------|-------:|------------|
| `grok-4.7-xhigh` dentro das janelas Grok | 285 271 951 | IDE / outro pin. Não somar ao medium |
| `composer-2.5` dentro das janelas Grok | 155 591 548 | stack do agente, pool Cursor Models |
| `grok-4.7-medium` 11 nov 19:39:01 UTC | 89 735 | exclusão pedida (painel “Nov 5, 07:39 PM”, 89.7K). Uma linha, conferida |
| `glm-5.2-high` `Kind=Free`, 11 nov 16:21–16:31 UTC | 16 980 566 | durante `main-case-15` C. Está no 276,5M do painel, não no Included |
| Estratos Sol (setembro) | 0 neste ciclo | 60+60 registros locais, sem evento neste export |

## Leitura para a monografia

1. Custo do pin: `grok-4.7-medium` e `glm-5.2-high` Included, na janela do job, mais a fatia de 12 out.
2. Token científico do job: `service_total_tokens`. No Grok novo o CSV Total fica 40% acima porque o Total carrega cache read.
3. Não misturar xhigh, composer, bots, Qwen nem a linha de 89,7K.
