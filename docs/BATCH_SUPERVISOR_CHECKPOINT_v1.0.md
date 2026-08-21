# Checkpoint — pilot-batch-supervisor-v1.0

Congela o supervisor de lote sequencial **antes** de qualquer gasto novo sob esta tag.

## Tag

| Campo | Valor |
|-------|-------|
| Tag | `pilot-batch-supervisor-v1.0` |
| Escopo | operacional (não muda desenho A–D, prompts, modelo, estatística) |
| Política | `docs/BATCH_EXECUTION_POLICY.md` |

## Checklist congelado

| Item | Status |
|------|--------|
| Testes simulados sem Luna | `tests/test_batch_supervisor.py` |
| Fila exata real-case-02 | B→C→D→A; bloco autorizado D→A |
| Sequencial / sem paralelismo | sim |
| Reusa `run` + `evaluate` validados | sim |
| Avança em `valid_success` / `valid_failure` | sim |
| Para em anomalia / token_stop / policy / fora dos testes / accounting inválido | sim |
| Sem repetição automática | sim |
| Proteção anti-reexecução de unidade concluída | `skip_completed` (default); `--force-rerun` explícito |
| Motivo de parada ao fechar fila | `case_completed` |

## Histórico de gasto sob o supervisor

O primeiro gasto Luna com o supervisor ocorreu no commit `88792a6` (bloco D→A do real-case-02), **antes** desta tag formal. Esta tag inclui a proteção `skip_completed` e o motivo `case_completed`.

| Cond | Run | Outcome | service |
|------|-----|---------|--------:|
| D | `20260821T170757Z-real-case-02-D-luna-r1-ed9b4422` | valid_success | 481272 |
| A | `20260821T171231Z-real-case-02-A-luna-r1-0432a964` | valid_success | 626726 |

Após A: **STOP** obrigatório — não iniciar real-case-03 sem GO novo.
