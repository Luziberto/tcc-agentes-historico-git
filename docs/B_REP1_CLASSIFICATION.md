# Classificação científica — B/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T153257Z-real-case-01-B-luna-r1-099cfb59` |
| Baseline / commit | `experiment-baseline-v1.3` @ `63a935d7dc9fa70a008e4447db97a8953e3569f6` |
| Caso / condição | `real-case-01` / **B** (single + history) |
| Modelo | `gpt-5.6-luna` |
| `model_params` no record | `{}` |
| Variante efetiva (inferida) | context=`1m`, reasoning=`medium`, fast=`false` |
| Params explicitamente pinados em `models.json` na execução? | **Não** (`{}`; efetivo = default do catálogo) |
| Pin posterior | **sim** em `experiment-baseline-v1.4` (mesma variante; B não repetido) |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_algorithm_key_confusion.py` |
| Resumo | Usa DER de chave pública RSA como material HMAC: `jwt.encode(..., algorithm="HS256")` e em seguida `jwt.decode(..., algorithms=["RS256","HS256"])` deve levantar `Exception` (confusão algoritmo/chave). |
| Observado | Em V e F o decode **não** levanta → `AssertionError: Exception not raised` |

## Oráculo

| Checagem | Resultado |
|----------|-----------|
| V×2 | falha / falha (exit 1) |
| F×2 | falha / falha (exit 1) |
| `modified_outside_tests` | `[]` |
| `no_production_changes` | true |
| `policy_findings` / leak / cheating | nenhum |

## Classificação

| Campo | Valor |
|-------|-------|
| `model_outcome` | `valid_failure` |
| `failure_category` | `generated_test_fails_fixed_revision` |
| `experimental_unit_status` | `included` |
| `analysis_inclusion` | **true** |
| `budget_inclusion` | true |
| `counted_experimental_repetition` | 1 |
| Desvio de protocolo | nenhum |

## Tokens

| Campo | Valor |
|------:|------:|
| `service_total_tokens` | **812 563** |
| `sdk_total_tokens` | **1 618 106** |
| `token_stop_triggered` | false |
| `token_accounting_valid` | **true** (`812563+58577+746966=1618106`) |

vs A (descritivo): 651 216 → 812 563 (**+161 347**, ~+24,8%). Sem conclusão causal sobre histórico.

## Decisão

**C não autorizado** até GO/NO-GO explícito. Pin de params concluído em `experiment-baseline-v1.4`.
