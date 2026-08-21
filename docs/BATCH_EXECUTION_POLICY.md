# Política operacional — execução em lote por caso

**Tipo:** otimização operacional (não alteração experimental).  
**Não muda:** condições A–D, prompts, modelo, limiar, estatística, sample freeze científico.

## Motivação

As paradas após cada job foram precaução na calibração (harness, tokens, painel). Com
`docs/PANEL_RECONCILE_POLICY.md` e match harness↔painel no real-case-01, o lote
sequencial por caso é seguro.

## Comportamento

| Item | Regra |
|------|--------|
| Ordem | Fila congelada em `sample_freeze` (`execution_order`) |
| Paralelismo | **Não** |
| Auto-retry | **Nunca** |
| Avanço | `valid_success`, `valid_failure`, ou falha de modelo prevista |
| Parada imediata | harness/Docker error; fora dos testes; policy/leak; hash/config divergente; params ≠ 1m/medium/false; accounting inválido; `token_stop_triggered`; artefato/avaliação ausente |
| Painel | Conforme `PANEL_RECONCILE_POLICY.md` (fechamento do caso) |
| GO humano | Por **caso** (ou anomalia), não por condição |

## CLI

```bash
tcc-pilot batch-plan --case real-case-02 --from-condition D
tcc-pilot batch-run  --case real-case-02 --from-condition D --confirm-spend
```

Implementação: `tcc_pilot.batch_gates`, `tcc_pilot.batch_supervisor`.
