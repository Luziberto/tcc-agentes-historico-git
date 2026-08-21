# Classificação científica — real-case-03 / D/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T175523Z-real-case-03-D-luna-r1-ddacc45c` |
| Commit execução | `e4e68c3` · supervisor `pilot-batch-supervisor-v1.0` |
| Caso / condição | `real-case-03` / **D** (multi + history) — ordem C→D→A→B |
| Modelo / variante | `gpt-5.6-luna` · `{"context": "1m", "fast": "false", "reasoning": "medium"}` |
| Package sha256 | `cb8e034a45ed19dc36ec9e17a2d4291c9ef24a225e28661daeec534cfbc68845` |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_directory_app_symlink_escape.py` |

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
| `service_total` | **913661** |
| `sdk_total` (audit) | 1815255 |
| `token_stop_triggered` | false |

Painel detalhado: fechamento do caso 03.

## Artefatos (sha256)

| Path | sha256 |
|------|--------|
| record.json | `ea2ef0654721b696557eecb9a8ca2e639d2674539713b56264874833c836b14b` |
| generated_tests/ | `0a38d38988a05b811a4db85c741c688e1d4d95949889f6b02dd29219307bec1c` |
| phases/ | `316baf0f44f5a79097e5768ba23ee3cf69df05595f87869bdcf466786b1c4db7` |
| result dir | `c25fa3f2fdf7adf1caeeb1c2a4fa9ca69f3e686447375621fa26c490a6c6ec9f` |
