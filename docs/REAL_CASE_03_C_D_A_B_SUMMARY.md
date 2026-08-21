# Resumo C–D–A–B — real-case-03

Baseline v1.4 · lote completo @ `e4e68c3` · supervisor `pilot-batch-supervisor-v1.0`  
Ordem latin-square **C→D→A→B** · `stop_reason=case_completed`

| Cond | Commit execução | Orch | Ctx | Outcome | failure_category | service | Teste |
|------|-----------------|------|-----|---------|------------------|--------:|-------|
| C | `e4e68c3` | multi | snapshot | valid_failure | generated_test_fails_fixed_revision | 710697 | `test_real_case_03_crlf_headers.py` |
| D | `e4e68c3` | multi | history | valid_failure | generated_test_fails_fixed_revision | 913661 | `test_directory_app_symlink_escape.py` |
| A | `e4e68c3` | single | snapshot | valid_failure | generated_test_fails_fixed_revision | 578423 | `test_directory_symlink_escape.py` |
| B | `e4e68c3` | single | history | valid_failure | generated_test_fails_fixed_revision | 654762 | `test_header_injection_regression.py` |

| Unidades válidas | 4/4 |
| Sucessos / falhas válidas | 0 / 4 |
| Σ service_total | **2857543** (= 710697+913661+578423+654762) |
| Desvios de protocolo | 0 |
| Motivo de parada | **`case_completed`** |

## Tags de fechamento (imutáveis)

| Tag | Commit | Status |
|-----|--------|--------|
| `real-case-03-complete-v1.0` | `ba3da09` | fechamento final (ciência + painel + pool) |

## Invariantes comuns (4/4)

| Invariante | Valor |
|------------|-------|
| `analysis_inclusion` | **true** |
| Repetição experimental contabilizada | **1** |
| `token_stop_triggered` | **false** |
| Accounting | **válido** |
| `model_params` | **1m / medium / false** |
| Alteração fora dos testes | **nenhuma** |
| Policy / leak | **nenhum** |
| Package sha256 | `cb8e034a45ed19dc36ec9e17a2d4291c9ef24a225e28661daeec534cfbc68845` (= freeze) |

## Hashes dos diretórios de resultado

| Cond | run_id | result_dir sha256 |
|------|--------|-------------------|
| C | `20260821T175059Z-real-case-03-C-luna-r1-5b5f5450` | `b18c34e6aa86038c7b5ac96d68bb36f45692f93d3ef016fe84c51cde7f70f1fd` |
| D | `20260821T175523Z-real-case-03-D-luna-r1-ddacc45c` | `c25fa3f2fdf7adf1caeeb1c2a4fa9ca69f3e686447375621fa26c490a6c6ec9f` |
| A | `20260821T180010Z-real-case-03-A-luna-r1-65450e76` | `96e18553bec1d89dabb8c3ea12723b77a191e5ffdf3e6ea39bb885a00664f4ef` |
| B | `20260821T180334Z-real-case-03-B-luna-r1-be98e11a` | `b612c58a1ed2a340e5abf7362a95d3f9645763cf0b1f9c439fbe9990a9729d0c` |

## Painel / pool (fechamento)

| Checagem | Resultado |
|----------|-----------|
| Σ Total Tokens Luna (16 fases) | **2857543** |
| Match harness ↔ painel | **exato** (UI arredondado; fases alinhadas) |
| Status | **Included** |
| Modelo UI | **gpt-5.6-luna-medium** |
| Max Mode | **No** |
| Linhas `auto` | **ignoradas** (ex.: 688.4K) |

| Cond | Fases painel (Total, ordem de fase) | Soma |
|------|-------------------------------------|-----:|
| C | 168803 + 333116 + 81262 + 127516 | 710697 |
| D | 515296 + 201038 + 82717 + 114610 | 913661 |
| A | 174576 + 48381 + 49658 + 305808 | 578423 |
| B | 216314 + 60702 + 61712 + 316034 | 654762 |

### Snapshot do pool

```
Pool observado em: 2026-08-21 15:10 -03
Uso: 1.3%
Residual exibido ou estimado: ~US$ 19.74
Tokens UI: 8.6M
Modelo: gpt-5.6-luna-medium
```

Residual: `20 × (1 − 1.3/100) = 19.74`.  
Pool início do caso: 0.9% · ~US$ 19.82 · 5.8M.

Amostra metodológica: **12/12** unidades científicas.

**STOP** — nenhum caso novo sem GO explícito.
