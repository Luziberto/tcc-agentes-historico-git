# Classificação científica — real-case-02 / B/rep1

| Campo | Valor |
|-------|-------|
| Run | `20260821T163348Z-real-case-02-B-luna-r1-21950837` |
| Baseline | `experiment-baseline-v1.4` · checkpoint `v1.4.1` |
| Caso 01 encerrado | `real-case-01-complete-v1.0` @ `2e9fe89` |
| Caso / condição | `real-case-02` / **B** (single + history) — 1ª unidade da ordem B→C→D→A |
| Modelo | `gpt-5.6-luna` |
| `model_params` | `{"context": "1m", "fast": "false", "reasoning": "medium"}` |
| Package hash | `bb261202c9dee7cada1f2497500cd622a40ed282c2ec1b1f209ea0f679b24305` (validado no preflight) |

## Teste gerado

| Campo | Valor |
|-------|-------|
| Arquivo | `test_svg_xlink_javascript.py` |
| Resumo | `bleach.clean` em SVG com `xlink:href` ofuscado (`java&#x73;cript:…`); após limpeza não deve restar `javascript:` nem âncora com href/xlink:href scriptável. |

## Oráculo

| Checagem | Resultado |
|----------|-----------|
| V×2 | falha / falha (exit 1) |
| F×2 | passa / passa (exit 0) |
| fora dos testes | `[]` |
| policy / leak | nenhum |

## Classificação

| Campo | Valor |
|-------|-------|
| `model_outcome` | **`valid_success`** |
| `failure_category` | `success` |
| `analysis_inclusion` | **true** |
| `counted_experimental_repetition` | 1 |
| desvio de protocolo | nenhum |

## Tokens

| Campo | Valor |
|-------|------:|
| service_total | **809796** |
| sdk_total (audit) | 1612803 |
| accounting | valid (809796+68618+734389=1612803) |
| stop | false |
| ≈US$ lista | 0.039941 |

Fases service: [205114, 63993, 66206, 474483]

Painel detalhado: **adiado ao fechamento do caso 02** (política `docs/PANEL_RECONCILE_POLICY.md`); harness é fonte científica deste job. Total canônico = **809796**.

## Artefatos (sha256)

| Path | sha256 |
|------|--------|
| record.json | `fbc07259b2497bd661340ffbef92cff647d4c7025f00615fb3d04842223c9a03` |
| generated_tests/ | `083fa0ee4f446ce3d079ba83fa6fb75c6f7161304dba9ee07fa6cd466a291dde` |
| phases/ | `09a946b797981dab56642fffd8d1801937679cfeb6bb51e0bbd1538298a4d763` |
| result dir | `2decc23d06423bc0e00e91a11da89e606a485b9e01eeec5681ee2a06da4aab1b` |

**STOP** — C do real-case-02 não autorizado. Não repetir B automaticamente.
