# Taxonomia das falhas válidas — piloto metodológico

Seis unidades com `model_outcome=valid_failure` e  
`failure_category=generated_test_fails_fixed_revision` (V×2 falha, F×2 falha).

| ID | Caso | Cond | Família | Teste | Interpretação |
|----|------|------|---------|-------|----------------|
| F1 | PyJWT | B | `oracle_overconstraint_crypto` | `test_algorithm_key_confusion.py` | Oráculo gerado não isola o fix. |
| F2 | Bleach | C | `oracle_overconstraint_sanitizer` | `test_svg_animation_security.py` | Overconstraint em sanitização SVG. |
| F3 | WebOb | C | `wrong_vulnerability_surface` | `test_real_case_03_crlf_headers.py` | Headers/CRLF ≠ Location redirect. |
| F4 | WebOb | D | `wrong_vulnerability_surface` | `test_directory_app_symlink_escape.py` | Path/symlink ≠ CWE-601. |
| F5 | WebOb | A | `wrong_vulnerability_surface` | `test_directory_symlink_escape.py` | Idem F4 (single). |
| F6 | WebOb | B | `wrong_vulnerability_surface` | `test_header_injection_regression.py` | Header injection ≠ redirect. |

## Contagens

| Família | n | Casos |
|---------|--:|-------|
| `oracle_overconstraint_*` | 2 | PyJWT, Bleach |
| `wrong_vulnerability_surface` | 4 | WebOb apenas |

Implicação: no experimento principal, reportar além do binário sucesso/falha uma flag de **alinhamento ao alvo** (CWE/oráculo privado).
