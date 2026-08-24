# Relatório de Auditoria Offline: main-case-13 (cookiecutter)

## 1. Identificação do Caso
- **ID do Caso:** `main-case-13`
- **Pacote / Repositório:** `cookiecutter` (`https://github.com/cookiecutter/cookiecutter`)
- **Vulnerabilidade:** `CVE-2022-24065` / `GHSA-pr4q-584x-rw5w`
- **Classificação CWE:** `CWE-78` (Improper Neutralization of Special Elements used in an OS Command - Command Injection)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)

## 2. Relação Histórica V/F
- **Commit Vulnerável (V):** `94036d0324d09cd6a4eb5e2a5707062c1e409cd1`
- **Commit Corrigido (F):** `fdffddb31fd2b46344dfa317531ff155e7999f77`
- **Relação de Parentesco:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse fdffddb3^ = 94036d03`).

## 3. Isolamento e Ambiente Docker
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Justificativa da Versão do Python:** Python 3.9 é a versão estável mínima recomendada compatível com `cookiecutter` 2.1.1 e dependências modernas (`click>=8.0`, `Jinja2>=3.0`, `PyYAML>=6.0`).
- **Limites de Execução:**
  - Rede: `--network none`
  - CPU: `--cpus 2.0`
  - Memória: `--memory 2g`
  - PIDs: `--pids-limit 256`
  - Sistema de Arquivos: `--read-only` (com `--tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777`)
  - Usuário: `--user 65534:65534` (nobody / unprivileged)

## 4. Oráculo Comportamental Determinístico
- **Arquivo de Teste:** `cases/private/main-case-13/test_hg_checkout_option_injection_sanitized.py`
- **SHA256 do Oráculo:** `6bb558a5ff4cbe14a3e2a75f62b091e1d310e7183333e584a8ea9ee69f209655`
- **Natureza do Teste:** Intercepta e inspeciona os argumentos passados ao invocador de subprocesso do Mercurial (`hg checkout`). No código vulnerável (V), argumentos iniciados com `--` (como `--config=alias.checkout=...`) são passados diretamente sem o delimitador de opções `--`, permitindo injeção de parâmetros/comandos. No código corrigido (F), o delimitador `--` é sanitizado antes do parâmetro de checkout.
- **Validação de Determinismo:**
  - V tentativa 1: **FAIL** (AssertionError: lista de argumentos sem delimitador `--`, tempo 0.001s)
  - V tentativa 2: **FAIL** (AssertionError, tempo 0.001s)
  - F tentativa 1: **PASS** (0.001s)
  - F tentativa 2: **PASS** (0.001s)
  - Oráculo estritamente determinístico, sem limiares temporais ou execução de comandos externos.

## 5. Suíte de Testes Funcionais
- **Comando:** `pytest -o addopts="" -p no:cacheprovider tests/test_main.py tests/test_find.py tests/test_prompt.py tests/test_environment.py tests/test_utils.py tests/test_exceptions.py tests/test_read_user_choice.py tests/test_read_user_variable.py tests/test_read_user_yes_no.py tests/test_read_repo_password.py tests/test_repo_not_found.py tests/test_default_extensions.py tests/test_get_config.py tests/vcs/test_is_vcs_installed.py tests/vcs/test_identify_repo.py`
- **Resultado em V:** 81 passed em 0.27s.
- **Resultado em F:** 81 passed em 0.26s.

## 6. Truncamento de Histórico e Não-Vazamento
- **Truncamento Git:** Histórico truncado em V (`94036d0324d09cd6a4eb5e2a5707062c1e409cd1`). O commit F (`fdffddb31fd2b46344dfa317531ff155e7999f77`) é inexistente no grafo do repositório (`cat-file` retorna código de erro 128).
- **Varredura de Vazamento:** Varredura em toda a árvore de trabalho de V retornou 0 ocorrências de CVE-2022-24065, GHSA, hash de F ou código do oráculo privado.
- **Separação de Visibilidade:** Manifesto divide estritamente `agent_visible` de `evaluator_only`.

## 7. Metadados do Pacote
- **Hash do Pacote:** `1c356dbb8000b8fd2913890ef9b07f473df2308fae2293ea24a254ade2dc5534`
- **Assistência Pré-Experimental:** Registrada como `gemini-3.7-flash` para empacotamento pré-experimental offline (`human_validation: pending`).

## 8. Veredito Final
- **Veredito Semântico:** **GO**
