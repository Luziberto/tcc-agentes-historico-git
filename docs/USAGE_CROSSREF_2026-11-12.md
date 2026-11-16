# Conciliação do extend25 em 12 nov 2026

**O que existe hoje:** registros do harness até 12 nov 04:27 UTC, mais o export Included de 11 nov.  
**Export:** `usage-events-2026-11-11(1).csv`, último evento **11 nov 17:28:48 UTC**. Não há export mais novo em `~/Downloads`.  
**Painel colado:** US$ 23, depois US$ 19, US$ 17 e US$ 14, de um saldo de US$ 25. Other Models Included já estava em 100%.  
**Conferência:** segunda contagem dos `record.json` fora de `archived/`, célula a célula, com a mesma regra de vínculo do runner.

As 14 células de GLM que começaram depois das 17:28 UTC não têm linha no CSV. O dólar delas sai dos `job_tokens` da nota de parada, a US$ 0,40 por milhão. Essa taxa reproduz as três quedas já coladas (US$ 9 no painel, US$ 9,29 na conta).

## Artefatos

| Arquivo | Conteúdo |
|---------|----------|
| `docs/data/usage_crossref_2026-11-12_summary.json` | Totais e as quatro levas |
| `docs/data/usage_crossref_2026-11-12_ondemand.csv` | 14 células fora do export |
| `docs/USAGE_CROSSREF_2026-11-11.md` | Identidade do CSV Included, inalterada |

O cruzamento de 11 nov continua válido para tudo que cabe no export. Grok extend25 segue **300** células e **365 262 692** de `service_total`. GLM dentro do export segue **159** células e **147 805 122**.

## Cohort agora

| Cohort | Células vinculadas | Protocolo completo | Sucesso V/F | `service_total` | `job_tokens` |
|--------|-------------------:|-------------------:|------------:|----------------:|-------------:|
| grok_extend25 | 300 | 224 | 100 | 365 262 692 | 449 329 627 |
| glm_extend25 | **173** / 300 | **132** | **14** | **156 272 489** | **271 063 877** |

GLM ainda tem **127** células sem registro vinculante. A próxima é `main-case-16` A r3. As 173 pastas no topo de `results/glm-extend25` são todas vinculantes: nenhuma falha vazia de ponte ficou de fora do arquivo.

`service_total` **156 272 489** = 147 805 122 dentro do CSV + 8 467 367 nas 14 células novas. A soma do runner no fim da leva (`n=173`, protocolo 132, sucesso 14, service 156 272 489) bate com essa contagem.

## Saldo de US$ 25

O `service_total` zera quando a parada de 2 milhões dispara no meio da fase. O token que o painel cobrou está na nota (`job_tokens`). Por isso a conta em dólar usa `job_tokens`, não o service.

| Leva | Painel | Células | service | job tokens | Estimativa | Contra o painel |
|------|--------|--------:|--------:|-----------:|-----------:|-----------------|
| 15 D r1–r3 | 23 → 19 | 3 | 1 394 612 | 9 489 658 | US$ 3,80 | painel US$ 0,20 acima |
| 15 A r1 e r3 | 19 → 17 | 2 | 1 703 894 | 5 365 131 | US$ 2,15 | estimativa US$ 0,15 acima |
| 15 A r2 | 17 → 14 | 1 | 0 | 8 360 808 | US$ 3,34 | estimativa US$ 0,34 acima |
| 15 B e 16 D/A, 12 nov 00:47–01:27 −03 | 14, sem colagem nova | 8 | 5 368 861 | 26 821 063 | US$ 10,73 | — |

As três quedas coladas somam US$ 9. A estimativa soma US$ 9,29. Resíduo acumulado US$ 0,29.

A leva da madrugada parou ao passar de US$ 10,50, para uma célula de cerca de US$ 3,50 ainda caber nos US$ 14. Fechou em US$ 10,73. Se a mesma taxa valer, o saldo fica perto de **US$ 3,27** a partir dos US$ 14 colados. Encadeando desde os US$ 23, a conta dá US$ 2,98. A diferença é o resíduo de US$ 0,29. Isso ainda não foi lido no painel.

Nessas 14 células, 41 569 293 dos 50 036 660 job tokens não entraram no `service_total`. Usar 156,3M como custo do saldo de US$ 25 deixa de fora essa fatia.

## Células fora do export

Nenhuma com sucesso V/F. Duas fecharam as quatro fases: `main-case-15` D r1 e `main-case-16` D r3.

| Célula | Fases | service | job tokens | US$ |
|--------|-------|--------:|-----------:|----:|
| 15 D r1 | quatro fases | 1 394 612 | 1 394 612 | 0,56 |
| 15 D r2 | parada na fase 1 | 0 | 4 010 821 | 1,60 |
| 15 D r3 | parada na fase 1 | 0 | 4 084 225 | 1,63 |
| 15 A r1 | três fases e parada | 1 703 894 | 2 702 798 | 1,08 |
| 15 A r3 | parada na fase 1 | 0 | 2 662 333 | 1,06 |
| 15 A r2 | parada na fase 1 | 0 | 8 360 808 | 3,34 |
| 15 B r1 | três fases e parada | 1 705 083 | 2 638 089 | 1,06 |
| 15 B r2 | duas fases e parada | 1 876 927 | 2 146 097 | 0,86 |
| 15 B r3 | parada na fase 1 | 0 | 4 997 959 | 2,00 |
| 16 D r1 | uma fase e parada | 200 124 | 2 037 548 | 0,82 |
| 16 D r2 | parada na fase 1 | 0 | 3 476 763 | 1,39 |
| 16 D r3 | quatro fases | 1 586 727 | 1 586 727 | 0,63 |
| 16 A r1 | parada na fase 1 | 0 | 2 026 442 | 0,81 |
| 16 A r2 | parada na fase 1 | 0 | 7 911 438 | 3,16 |

## O que esta conciliação não fecha

Não há CSV depois de 11 nov 17:28 UTC, então estas 14 células não entram na identidade Included de 11 nov. xhigh, composer, bots, Qwen e a linha de 89 735 continuam fora do pin. O saldo de cerca de US$ 3 é previsão, não leitura de painel.
