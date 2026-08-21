# Classificação científica — real-case-03 / A/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T180010Z-real-case-03-A-luna-r1-65450e76` |
| Commit execução | `e4e68c3` · supervisor `pilot-batch-supervisor-v1.0` |
| Caso / condição | `real-case-03` / **A** (single + snapshot) — ordem C→D→A→B |
| Modelo / variante | `gpt-5.6-luna` · `{"context": "1m", "fast": "false", "reasoning": "medium"}` |
| Package sha256 | `cb8e034a45ed19dc36ec9e17a2d4291c9ef24a225e28661daeec534cfbc68845` |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_directory_symlink_escape.py` |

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
| `service_total` | **578423** |
| `sdk_total` (audit) | 1151071 |
| `token_stop_triggered` | false |

Painel detalhado: fechamento do caso 03.

## Artefatos (sha256)

| Path | sha256 |
|------|--------|
| record.json | `66e724d0351155b724404d377a7798244a13cfb233e7500aefd3a1de5a3361c5` |
| generated_tests/ | `ecc709b1051b65ddf4f490d1d5a6fcb0c1b61fa47524457714e1fda3cbcb50e0` |
| phases/ | `d16f840b248de2915a9991c0c8257b972860a275458d5cf05832c733b97a9360` |
| result dir | `96e18553bec1d89dabb8c3ea12723b77a191e5ffdf3e6ea39bb885a00664f4ef` |
