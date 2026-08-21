# Classificação científica — real-case-03 / B/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T180334Z-real-case-03-B-luna-r1-be98e11a` |
| Commit execução | `e4e68c3` · supervisor `pilot-batch-supervisor-v1.0` |
| Caso / condição | `real-case-03` / **B** (single + history) — ordem C→D→A→B |
| Modelo / variante | `gpt-5.6-luna` · `{"context": "1m", "fast": "false", "reasoning": "medium"}` |
| Package sha256 | `cb8e034a45ed19dc36ec9e17a2d4291c9ef24a225e28661daeec534cfbc68845` |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_header_injection_regression.py` |

## Oráculo

| Checagem | Resultado |
|----------|-----------|
| V×2 | [1, 1] |
| F×2 | [1, 1] |
| fora dos testes | `[]` |
| policy / leak | nenhum |

## Classificação

| Campo | Valor |
|-------|-------|
| `model_outcome` | **`valid_failure`** |
| `failure_category` | `generated_test_fails_fixed_revision` |
| `analysis_inclusion` | **true** |
| `counted_experimental_repetition` | 1 |
| desvio / anomalia | nenhum (`token_stop=false`, accounting válido) |

## Tokens (harness)

| Campo | Valor |
|-------|------:|
| `service_total` | **654762** |
| `sdk_total` (audit) | 1303380 |
| `token_stop_triggered` | false |

Painel detalhado: fechamento do caso 03.

## Artefatos (sha256)

| Path | sha256 |
|------|--------|
| record.json | `de65546b98a4bc1fa6e904fb8fca077448b73823c18de0b2b24d19ace23a9552` |
| generated_tests/ | `bcd4daaa3041979641a9a884c34571e86cdf4938a1e78abfcb3b478292a6ad04` |
| phases/ | `d560173c545988142ef0d693848c57ffccf36a9e223185afa458b4220a6fb027` |
| result dir | `b612c58a1ed2a340e5abf7362a95d3f9645763cf0b1f9c439fbe9990a9729d0c` |
