# Resumo B–C–D–A — real-case-02

Baseline v1.4 · lote D→A @ `88792a6` · ordem latin-square **B→C→D→A**  
Supervisor congelado: `pilot-batch-supervisor-v1.0` · `stop_reason=case_completed`

| Cond | Orch | Ctx | Outcome | failure_category | service | Teste |
|------|------|-----|---------|------------------|--------:|-------|
| B | single | history | valid_success | success | 809796 | `test_svg_xlink_javascript.py` |
| C | multi | snapshot | valid_failure | generated_test_fails_fixed_revision | 587570 | `test_svg_animation_security.py` |
| D | multi | history | valid_success | success | 481272 | `test_numeric_character_reference_uri.py` |
| A | single | snapshot | valid_success | success | 626726 | `test_numeric_entity_protocol.py` |

| Unidades válidas | 4/4 |
| Sucessos / falhas válidas | 3 / 1 |
| Σ service_total | **2505364** |
| Desvios de protocolo | 0 |
| Motivo de parada | **`case_completed`** |

## Hashes (lote D→A)

| Cond | result_dir sha256 |
|------|-------------------|
| D | `e2dfa493353402a77958ceb04559c6bc37aaa782fbb5629aa57468db97c22eea` |
| A | `b4bb9c0f01554e7b0a67509b5af9f87c9ca017aa5f7fd17529f1cd02491a2f61` |

Classificações: `docs/REAL_CASE_02_D_REP1_CLASSIFICATION.md`, `docs/REAL_CASE_02_A_REP1_CLASSIFICATION.md`.

## Painel / pool

Snapshot/export final do painel: **pendente** (ação do pesquisador no fechamento do caso; ver `PANEL_RECONCILE_POLICY.md`).

**STOP** — real-case-03 não autorizado até GO + conferência de pool.
