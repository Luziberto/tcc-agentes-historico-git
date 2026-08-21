# Classificação científica — real-case-02 / C/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T165718Z-real-case-02-C-luna-r1-5399097d` |
| Commit execução | `fd988e3` · baseline v1.4 / checkpoint v1.4.1 |
| Caso / condição | `real-case-02` / **C** (multi + snapshot) — ordem B→C→D→A |
| Modelo / variante | `gpt-5.6-luna` · `{"context": "1m", "fast": "false", "reasoning": "medium"}` |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_svg_animation_security.py` |
| Resumo | `bleach.clean` em SVG com `<animate attributeName="href" values="javascript:…">`; resultado não deve conter `javascript:`. |

## Oráculo

| Checagem | Resultado |
|----------|-----------|
| V×2 | falha / falha (exit 1) |
| F×2 | falha / falha (exit 1) |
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
| `service_total` | **587570** |
| `sdk_total` (audit) | 1162418 |
| `token_stop_triggered` | false |

Painel detalhado: adiado ao fechamento do caso 02.

## Artefatos (sha256)

| Path | sha256 |
|------|--------|
| record.json | `cf872e9134741586804526f6b76a99a7867a812dc3ce0e422a6cfe6f5ce1af34` |
| generated_tests/ | `3227211b1c8b34ce80a3708a237308ebbe0e4b3eb3c4af1778a197c77c73910c` |
| phases/ | `24b1069ebadb8ed2c6997d56dc98e752bbac1af25f3654b33fd766e0ac498ded` |
| result dir | `cf262f7f6133b1c04dc7f72826ae9d13251d44a45520406c2fb64cf4f20ea576` |

**STOP** — D não autorizado. Não repetir C.
