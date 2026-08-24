# Política operacional — execução em lote por caso

**Tipo:** otimização operacional (não alteração experimental).  
**Não muda:** condições A–D, prompts, modelo, limiar, estatística, sample freeze científico.

**Checkpoint:** tag `pilot-batch-supervisor-v1.0` · `docs/BATCH_SUPERVISOR_CHECKPOINT_v1.0.md`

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
| Unidade já concluída | **Não reexecuta** (default); usa artefato existente se gates de avanço passam |
| Avanço | `valid_success`, `valid_failure`, ou falha de modelo prevista |
| Parada imediata | harness/Docker error; fora dos testes; policy/leak; hash/config divergente; params ≠ 1m/medium/false; accounting inválido; `token_stop_triggered`; artefato/avaliação ausente |
| Fila esgotada | `stop_reason=case_completed` — não inicia o próximo caso |
| Painel | Conforme `PANEL_RECONCILE_POLICY.md` (fechamento do caso) |
| GO humano | Por **caso** (ou anomalia), não por condição |

## CLI

```bash
tcc-pilot batch-plan --case real-case-02 --from-condition D
tcc-pilot batch-run  --case real-case-02 --from-condition D --confirm-spend
# reexecução explícita (gasto novo):
tcc-pilot batch-run  --case real-case-02 --from-condition D --confirm-spend --force-rerun
```

Implementação: `tcc_pilot.batch_gates`, `tcc_pilot.batch_supervisor`.

## Fase principal (180 unidades)

Não usa `batch-run` por caso com GO entre casos. Usa `main-run`:

| Segmento | Jobs | GO humano |
|----------|------|-----------|
| Primeiro caso | 12 | sim, depois do caso |
| Restante | 168 | não (só anomalia automática) |

Teto global canônico provisório: 180 M (configurável; congelar após o orientador). Amostra: `config/main_sample_freeze_v1.0.json`. Política: `docs/MAIN_EXPERIMENT_PROTOCOL.md`.
