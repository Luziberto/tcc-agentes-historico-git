# Resumo B–C–D–A — real-case-02

Baseline v1.4 · ordem latin-square **B→C→D→A** · `stop_reason=case_completed`  
Supervisor: `pilot-batch-supervisor-v1.0` @ `5d6fa67` · lote D→A @ `88792a6`

| Cond | Commit execução | Orch | Ctx | Outcome | failure_category | service | Teste |
|------|-----------------|------|-----|---------|------------------|--------:|-------|
| B | `2e9fe89` | single | history | valid_success | success | 809796 | `test_svg_xlink_javascript.py` |
| C | `fd988e3` | multi | snapshot | valid_failure | generated_test_fails_fixed_revision | 587570 | `test_svg_animation_security.py` |
| D | `88792a6` | multi | history | valid_success | success | 481272 | `test_numeric_character_reference_uri.py` |
| A | `88792a6` | single | snapshot | valid_success | success | 626726 | `test_numeric_entity_protocol.py` |

| Unidades válidas | 4/4 |
| Sucessos / falhas válidas | 3 / 1 |
| Σ service_total | **2505364** (= 809796+587570+481272+626726) |
| Desvios de protocolo | 0 |
| Motivo de parada | **`case_completed`** |

## Tags de fechamento (imutáveis)

| Tag | Commit | Status |
|-----|--------|--------|
| `real-case-02-complete-v1.0` | `f1c8e55` | **fechamento prematuro** (ciência B–C–D–A ok; pool não reconciliado) — **preservada**; não mover / não apagar |
| `real-case-02-complete-v1.1` | *(pendente)* | `supersedes` v1.0 — só após snapshot de pool do pesquisador |

## Invariantes comuns (4/4)

| Invariante | Valor |
|------------|-------|
| `analysis_inclusion` | **true** |
| Repetição experimental contabilizada | **1** |
| `token_stop_triggered` | **false** |
| Accounting (`service + cw + cr = sdk_total`) | **válido** |
| `model_params` | **1m / medium / false** |
| Alteração fora dos testes | **nenhuma** |
| Policy / leak | **nenhum** |

## Hashes dos diretórios de resultado

| Cond | run_id | result_dir sha256 |
|------|--------|-------------------|
| B | `20260821T163348Z-real-case-02-B-luna-r1-21950837` | `2decc23d06423bc0e00e91a11da89e606a485b9e01eeec5681ee2a06da4aab1b` |
| C | `20260821T165718Z-real-case-02-C-luna-r1-5399097d` | `cf262f7f6133b1c04dc7f72826ae9d13251d44a45520406c2fb64cf4f20ea576` |
| D | `20260821T170757Z-real-case-02-D-luna-r1-ed9b4422` | `e2dfa493353402a77958ceb04559c6bc37aaa782fbb5629aa57468db97c22eea` |
| A | `20260821T171231Z-real-case-02-A-luna-r1-0432a964` | `b4bb9c0f01554e7b0a67509b5af9f87c9ca017aa5f7fd17529f1cd02491a2f61` |

Classificações: `REAL_CASE_02_{B,C,D,A}_REP1_CLASSIFICATION.md`.

## Painel / pool (fechamento)

Reconciliação canônica (harness = Total Tokens do painel):

| Checagem | Resultado |
|----------|-----------|
| Σ Total Tokens esperado | **2505364** |
| Match harness | **exato** |
| Status das linhas (esperado / protocolo) | **Included** |
| Modelo UI | **gpt-5.6-luna-medium** |
| Max Mode | **No** |
| Evidência parcial CSV | B/rep1 (`artifacts/usage-smoke-rc02b.csv`, gitignored): 4 fases Exact match · 809796 |

### Snapshot do pool (modelo de cópia literal)

```
Pool observado em: <data/hora>
Uso: X%
Residual exibido ou estimado: ~US$ Y.YY
Tokens UI: Z, se disponível
Modelo: gpt-5.6-luna-medium
```

Se o painel mostrar somente o percentual: `residual ≈ 20 × (1 − X/100)`.

| Snapshot pool (pesquisador) | Valor |
|-----------------------------|-------|
| % / residual / tokens UI | **pendente** — necessário para `real-case-02-complete-v1.1` |

**STOP** — real-case-03 bloqueado até `real-case-02-complete-v1.1` + GO explícito.
