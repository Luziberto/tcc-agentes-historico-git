# Classificação científica — D/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T162233Z-real-case-01-D-luna-r1-460604c6` |
| Baseline | `experiment-baseline-v1.4` · checkpoint `v1.4.1` |
| Caso / condição | `real-case-01` / **D** (multi + history) |
| Modelo | `gpt-5.6-luna` |
| `model_params` | `{"context": "1m", "fast": "false", "reasoning": "medium"}` |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_ec_ssh_hmac_rejection.py` |
| Resumo | `jwt.encode(..., key=OpenSSH ECDSA public key, algorithm=HS256)` deve levantar `InvalidKeyError`. |

## Oráculo

| Checagem | Resultado |
|----------|-----------|
| V×2 | falha / falha (exit 1) |
| F×2 | passa / passa (exit 0) |
| `modified_outside_tests` | `[]` |
| policy / leak | nenhum |

## Classificação

| Campo | Valor |
|-------|-------|
| `model_outcome` | **`valid_success`** |
| `failure_category` | `success` |
| `analysis_inclusion` | **true** |
| `counted_experimental_repetition` | 1 |

## Tokens

| Campo | Valor |
|-------|------:|
| service_total | **474882** |
| sdk_total (audit) | 939965 |
| accounting | valid (474882+156062+309021=939965) |
| stop | false |
| ≈US$ lista | 0.056877 |

Fases service: [144657, 164072, 79478, 86675]

Painel: **reconciliado** — Total **474882** Exact match (Included · gpt-5.6-luna-medium · Max Mode=No). Pool UI: 3.3M · 0.5%.

## Artefatos (sha256)

| Path | sha256 |
|------|--------|
| record.json | `b7d462c3537716e73b5b9fc67bf57f4d44904872b7bfc4617a4d9b1234d8ba35` |
| generated_tests/ | `6132ac0e663eb9a474c96e101e3e7155583edeb8becf83a9503e96c485088517` |
| phases/ | `70ae3471cd2cc1044ddf88c14cd6b4246a24b04cc80e2c63b4aacbda58f52c94` |
| result dir | `fcd96583004733f8b75fe4f2ef8736e9b66e280e5bbaba318db182d9c677f322` |

**STOP** — real-case-02 não autorizado. Não repetir D.
