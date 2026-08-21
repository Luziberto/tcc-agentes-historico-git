# Experiment baseline v1.2

Tag: **`experiment-baseline-v1.2`**  
Freeze: `config/sample_freeze_v1.2.json`  
Does **not** move: `experiment-baseline-v1.0`, `experiment-baseline-v1.1`, `pilot-complete-v1.0`

| Field | Value |
|-------|-------|
| `token_stop_threshold` | **2 000 000** SDK tokens |
| `max_raw_cost_usd_per_job` | US$ 2.50 |
| First counted unit | real-case-01 / A / luna / experimental_repetition=1 |
| Luna at freeze | 0 |

## Why v1.2

| Baseline | Threshold | Issue |
|----------|-----------|-------|
| v1.0 | 250 000 (documented, **not enforced**) | A-exp-001 used ~1.40M SDK → `excluded_protocol_deviation` |
| v1.1 | **250 000** (enforced) | Would likely cancel before test generation |
| **v1.2** | **2 000 000** (enforced) | Runaway guard; conservative Luna list-price bound ≈ US$2.40 &lt; US$2.50 |

## GO checklist before counted A/rep1

- [ ] Working tree clean on immutable baseline tip
- [ ] 22 harness tests passing
- [ ] Prompts + case packages unchanged
- [ ] Threshold = 2 000 000 recorded in freeze
- [ ] Panel pool residual confirmed **by researcher** (do not spend the US$6 reserve)
- [ ] Explicit `--confirm-spend`
- [ ] Run only A/rep1 → evaluate → **stop**

**Financial authorization remains pending researcher panel balance confirmation.**
