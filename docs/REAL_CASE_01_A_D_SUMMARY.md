# Resumo A–D — real-case-01

Baseline: `experiment-baseline-v1.4` · checkpoint `v1.4.1` · modelo `gpt-5.6-luna` (1m/medium/false)

| Cond | Orch | Ctx | Outcome | failure_category | service_tokens | ≈US$ lista | Teste |
|------|------|-----|---------|------------------|---------------:|-----------:|-------|
| A | single | snapshot | valid_success | success | 651216 | 0.033074 | `test_ecdsa_ssh_key_not_accepted_as_hmac_secret.py` |
| B | single | history | valid_failure | generated_test_fails_fixed_revision | 812563 | 0.037954 | `test_algorithm_key_confusion.py` |
| C | multi | snapshot | valid_success | success | 478399 | 0.045583 | `test_hmac_rejects_ecdsa_ssh_public_key.py` |
| D | multi | history | valid_success | success | 474882 | 0.056877 | `test_ec_ssh_hmac_rejection.py` |

| Total service | 2417060 |
| Total ≈US$ lista Luna | **0.173488** |
| Sucessos / falhas válidas | 3 / 1 |

Todas as quatro unidades: `analysis_inclusion=true`, rep 1 contada. A-exp-001 excluída (fora desta tabela).

**STOP** — não iniciar real-case-02 sem autorização. Não repetir D automaticamente.

## Hashes dos diretórios de resultado

| Cond | run_id | result_dir sha256 |
|------|--------|-------------------|
| A | `20260821T151008Z-real-case-01-A-luna-r1-6a20a6b2` | `1a2673e942f401ccea4b82435c4661a3d4a0d36ff784bb7f93997a13ff646ee9` |
| B | `20260821T153257Z-real-case-01-B-luna-r1-099cfb59` | `d31bb2d5a5eb571a0896c4b2b219528c17478c228895abfc2d0a5f88f7fb48e3` |
| C | `20260821T160412Z-real-case-01-C-luna-r1-2a58af00` | `bd8dca4ad5e30d9faa85028695daee45619e60bd39b3c664e14d47d33b4bab2c` |
| D | `20260821T162233Z-real-case-01-D-luna-r1-460604c6` | `fcd96583004733f8b75fe4f2ef8736e9b66e280e5bbaba318db182d9c677f322` |

Pool UI pós-D (pesquisador): `gpt-5.6-luna-medium` · **3.3M** tokens · **0.5%** do pool incluído.

Fechamento formal: tag **`real-case-01-complete-v1.0`** → `2e9fe89` (4/4 válidas; panel complete; 0 desvios).
