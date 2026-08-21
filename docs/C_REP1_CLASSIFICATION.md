# Classificação científica — C/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T160412Z-real-case-01-C-luna-r1-2a58af00` |
| Baseline | `experiment-baseline-v1.4` · checkpoint execução `experiment-baseline-v1.4.1` (`5f8c404`) |
| Caso / condição | `real-case-01` / **C** (multi + snapshot) |
| Modelo | `gpt-5.6-luna` |
| `model_params` | `{"context": "1m", "fast": "false", "reasoning": "medium"}` (explícito; pin v1.4) |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_hmac_rejects_ecdsa_ssh_public_key.py` |
| Resumo | `jwt.encode(..., key=OpenSSH ECDSA public key, algorithm=HS256)` deve levantar `InvalidKeyError` (rejeitar chave assimétrica como segredo HMAC). |

## Oráculo

| Checagem | Resultado |
|----------|-----------|
| V×2 | falha / falha (exit 1) — behavioral |
| F×2 | passa / passa (exit 0) |
| `modified_outside_tests` | `[]` |
| `no_production_changes` | true |
| policy / leak / cheating | nenhum |

## Classificação

| Campo | Valor |
|-------|-------|
| `model_outcome` | **`valid_success`** |
| `failure_category` | `success` |
| `experimental_unit_status` | `included` |
| `analysis_inclusion` | **true** |
| `counted_experimental_repetition` | 1 |
| Desvio de protocolo | nenhum |

## Tokens

| Campo | Valor |
|------:|------:|
| `service_total_tokens` | **478399** |
| `sdk_total_tokens` | 945803 |
| `token_stop_triggered` | false |
| `token_accounting_valid` | **true** (478399+100542+366862=945803) |
| approx Luna list | ≈ US$0.045583 |

Fases (service): [146120, 178346, 58058, 95875]

Painel: **reconciliado** — Total **478399** Exact match por componente (Included · gpt-5.6-luna-medium · Max Mode=No).

## Decisão

**STOP** — D não autorizado. A/B não repetir.
