# Plano de uso dos US$ 41

O orçamento é tratado como teto, não como meta de gasto. O SDK registra tokens e dois valores: custo bruto equivalente e valor efetivamente cobrado. Créditos incluídos no plano podem aparecer com cobrança zero; por isso ambos são preservados.

## Etapas

| Etapa | Escopo | Regra de avanço |
|---|---|---|
| 0 | testes unitários e criação dos containers | sem IA |
| 1 | caso sintético, A, modelo econômico | pipeline e logs válidos |
| 2 | caso sintético, B/C/D, mesmo modelo | quatro células válidas |
| 3 | um caso real, A–D, mesmo modelo | custo observado aceitável |
| 4 | quatro casos reais, A–D, modelo econômico | reservar pelo menos US$ 6 |
| 5 | segundo/terceiro modelo em subamostra | somente com saldo medido |

Configuração inicial: teto contábil de US$ 35 e reserva de US$ 6. Como o SDK só confirma custo após cada turno, o limite é verificado entre fases; não é uma garantia transacional de cobrança. Execute um job por vez e confira também o painel do Cursor.

Não assuma que “Pro + saldo” corresponde exatamente a US$ 41 utilizáveis por qualquer modelo. Pools, descontos e créditos podem ser contabilizados de formas diferentes. O `doctor --online` valida disponibilidade dos modelos; a primeira execução mede o custo real da sua conta.

## Execuções excluídas

Execuções excluídas da análise estatística continuam contando no orçamento quando consomem tokens. Falhas de harness devem ser registradas separadamente, mas seus custos efetivamente cobrados são subtraídos do saldo disponível.

A-smoke-001 não conta cientificamente, mas pode ter consumido parte dos US$ 41.

Até o fechamento do piloto sintético (smoke + tool-probe + A-pilot-e2e), o log registra cerca de **261 mil tokens**. Esse consumo entra no orçamento operacional mesmo com `analysis_inclusion=false`. Reconciliar o saldo no painel do Cursor antes de iniciar a amostra real.

## Saldo reconciliado (painel do Cursor)

Preencher manualmente; nunca colar chaves.

| Campo | Valor |
|-------|-------|
| Saldo / créditos reportados | _pendente_ |
| Consultado em (UTC) | _pendente_ |
| Observações (pool/plano) | _pendente_ |

Sem esta reconciliação, não criar `experiment-baseline-v1.0` nem executar A/rep1.

