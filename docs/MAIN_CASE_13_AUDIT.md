# Relatório de Auditoria Offline: main-case-13 (cookiecutter)

- **ID do Caso:** `main-case-13`
- **Pacote / Repositório:** `cookiecutter` (`https://github.com/cookiecutter/cookiecutter`)
- **Vulnerabilidade:** `CVE-2022-24065` / `GHSA-f4q6-9qm4-h8j4`
- **Classificação CWE:** `CWE-78` (Improper Neutralization of Special Elements used in an OS Command - Command Injection)
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `94036d0324d09cd6a4eb5e2a5707062c1e409cd1`
- **Commit Corrigido (F):** `fdffddb31fd2b46344dfa317531ff155e7999f77`
- **Relação Genealógica:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse fdffddb3^ = 94036d03`).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-13/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-13/test_hg_checkout_option_injection_sanitized.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.45s (AssertionError: argumentos de checkout sem delimitador de sanitização `--`)
  - V Run 2: **FAIL (Exit 1)** em 0.39s
  - F Run 1: **PASS (Exit 0)** em 0.45s
  - F Run 2: **PASS (Exit 0)** em 0.39s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/test_main.py tests/test_find.py tests/test_prompt.py tests/test_environment.py tests/test_utils.py tests/test_exceptions.py tests/test_read_user_choice.py tests/test_read_user_variable.py tests/test_read_user_yes_no.py tests/test_read_repo_password.py tests/test_repo_not_found.py tests/test_default_extensions.py tests/test_get_config.py tests/vcs/test_is_vcs_installed.py tests/vcs/test_identify_repo.py`
- Resultado V: PASS (81 passed em 0.31s)
- Resultado F: PASS (81 passed em 0.38s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `94036d0324d09cd6a4eb5e2a5707062c1e409cd1`
- Commit F: ausente no grafo de V (cat-file exit 128).
