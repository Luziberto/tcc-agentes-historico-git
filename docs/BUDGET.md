# Plano de uso dos US$ 41

O orçamento é tratado como teto, não como meta de gasto. O SDK registra tokens e dois valores: custo bruto equivalente e valor efetivamente cobrado. Créditos incluídos no plano podem aparecer com cobrança zero; por isso ambos são preservados.

**Não forçar igualdade SDK ↔ painel.** O SDK soma input+output+cache (e raciocínio como subset); o painel reflete a contabilização do serviço (Included / on-demand).

## Etapas

| Etapa | Escopo | Regra de avanço |
|---|---|---|
| 0 | testes unitários e criação dos containers | sem IA |
| 1 | caso sintético, A, modelo econômico | pipeline e logs válidos |
| 2 | caso sintético, B/C/D, mesmo modelo | quatro células válidas |
| 3 | um caso real, A–D, mesmo modelo | custo observado aceitável |
| 4 | quatro casos reais, A–D, modelo econômico | reservar pelo menos US$ 6 |
| 5 | segundo/terceiro modelo em subamostra | somente com saldo medido |

Configuração: teto contábil US$ 35 + reserva US$ 6 (aspiracional). Pool **visível** no congelamento: ~US$ 20 incluídos. Um job por vez.

## Saldo do pool (painel)

| Momento | Pool | Uso | Residual aprox. |
|---------|------|-----|-----------------|
| Freeze v1.0 | US$ 20 | ~1% | ~US$ 19.80 |
| Pós A-exp-001 | US$ 20 | ~1% | ~US$ 19.80 |

Reserva obrigatória US$ 6 permanece.

## A-exp-001 — orçamento vs protocolo

| Campo | Valor |
|-------|-------|
| SDK | ≈ 1 403 219 tokens (~5,6× o teto 250 000) |
| Painel | ≈ 705 300 tokens (4 linhas Included) |
| `settled` | false; custo desconhecido ≠ US$0 |
| `token_cap_exceeded` | true |
| `token_cap_enforced` | false (v1.0) |
| `budget_inclusion` | true |
| `analysis_inclusion` | false (`excluded_protocol_deviation`) |
| `counted_experimental_repetition` | null |

Estimativa de lista Luna conservadora sugere que o teto de US$ 2,50/job provavelmente não foi estourado em dólares; o **painel** continua sendo a fonte final do saldo.

## Correção de limiar (baseline v1.2)

| Baseline | `token_stop_threshold` |
|----------|------------------------|
| v1.0 | 250 000 (não aplicado) |
| v1.1 | 250 000 (aplicado; inadequado pós A-exp-001 ≈1,40M SDK) |
| **v1.2** | **2 000 000** (aplicado; guarda de runaway; ≈US$2,40 no bound conservador de lista &lt; US$2,50) |

Saldo do pool: **confirmar no painel imediatamente antes do A contado**. Último relatório do pesquisador pós-A-exp-001: ainda ~1% / ~US$19,80 — **não substitui** a consulta atual.
