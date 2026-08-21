# Classificação científica — real-case-03 / C/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T175059Z-real-case-03-C-luna-r1-5b5f5450` |
| Commit execução | `e4e68c3` · supervisor `pilot-batch-supervisor-v1.0` |
| Caso / condição | `real-case-03` / **C** (multi + snapshot) — ordem C→D→A→B |
| Modelo / variante | `gpt-5.6-luna` · `{"context": "1m", "fast": "false", "reasoning": "medium"}` |
| Package sha256 | `cb8e034a45ed19dc36ec9e17a2d4291c9ef24a225e28661daeec534cfbc68845` |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_real_case_03_crlf_headers.py` |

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
| `service_total` | **710697** |
| `sdk_total` (audit) | 1409762 |
| `token_stop_triggered` | false |

Painel detalhado: fechamento do caso 03.

## Artefatos (sha256)

| Path | sha256 |
|------|--------|
| record.json | `dad9b2c01c4906a26e20132b5e89b7215039758670879714653f66e95f98c392` |
| generated_tests/ | `f9e4a21c81a3b8f49904b2da91b6cf9e0fc7015d6fd2bf95cb238b80dd4989d0` |
| phases/ | `3b3e723d9118553261c657705d1f341dda8e86b493b3a9d516651604077f70c4` |
| result dir | `b18c34e6aa86038c7b5ac96d68bb36f45692f93d3ef016fe84c51cde7f70f1fd` |
