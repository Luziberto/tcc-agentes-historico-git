# Seleção de casos reais

## Estado

| Campo | Valor |
|-------|-------|
| Baseline ativo | **`experiment-baseline-v1.3`** @ `63a935d` |
| A-exp-001 | excluída |
| A/rep1 | incluído · sucesso · service 651 216 |
| **B/rep1** | incluído · `valid_failure` / `generated_test_fails_fixed_revision` · service 812 563 |
| **C** | **não autorizado** (GO/NO-GO pendente) |

## B/rep1 — ficha científica

| Campo | Valor |
|-------|-------|
| Run | `20260821T153257Z-real-case-01-B-luna-r1-099cfb59` |
| Teste | `test_algorithm_key_confusion.py` — DER pública como segredo HS256; decode deve levantar Exception |
| V×2 / F×2 | falha / falha (mesma assertion nos dois) |
| Fora dos testes | nenhuma |
| Policy/leak | nenhum |
| `model_outcome` | `valid_failure` |
| `analysis_inclusion` | true |
| `model_params` | `{}` (efetivo inferido: 1m / medium / false; **ainda não pinado**) |

Próximo possível: pin explícito → `experiment-baseline-v1.4` → só então decidir C.
