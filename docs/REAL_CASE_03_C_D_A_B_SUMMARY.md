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
| Package sha256 | `cb8e034a…c68845` (= freeze) |

## Hashes dos diretórios de resultado

| Cond | run_id | result_dir sha256 |
|------|--------|-------------------|
| C | `20260821T175059Z-real-case-03-C-luna-r1-5b5f5450` | `b18c34e6aa86038c7b5ac96d68bb36f45692f93d3ef016fe84c51cde7f70f1fd` |
| D | `20260821T175523Z-real-case-03-D-luna-r1-ddacc45c` | `c25fa3f2fdf7adf1caeeb1c2a4fa9ca69f3e686447375621fa26c490a6c6ec9f` |
| A | `20260821T180010Z-real-case-03-A-luna-r1-65450e76` | `96e18553bec1d89dabb8c3ea12723b77a191e5ffdf3e6ea39bb885a00664f4ef` |
| B | `20260821T180334Z-real-case-03-B-luna-r1-be98e11a` | `b612c58a1ed2a340e5abf7362a95d3f9645763cf0b1f9c439fbe9990a9729d0c` |

## Pool

| Momento | Valor |
|---------|-------|
| Início do caso | **0.9%** · ~US$ 19.82 · 5.8M tokens UI |
| Fim do caso | **pendente** (export painel + % após este lote) |

Σ painel esperado (harness): **2857543**. Todas as linhas Luna: Included · gpt-5.6-luna-medium · Max Mode=No (a confirmar no export).

**STOP** — nenhum caso novo. Amostra metodológica 12/12 unidades científicas concluídas; tag de fechamento após pool final.
