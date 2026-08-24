# Relatório de Auditoria Offline: main-case-11 (MechanicalSoup)

## 1. Identificação do Caso
- **ID do Caso:** `main-case-11` (Substituto qualificado do slot 11 após NO-GO de `tornado`)
- **Pacote / Repositório:** `MechanicalSoup` (`https://github.com/MechanicalSoup/MechanicalSoup`)
- **Vulnerabilidade:** `CVE-2023-34457` / `GHSA-x456-3ccm-m6j4`
- **Classificação CWE:** `CWE-200` (Exposure of Sensitive Information to an Unauthorized Actor via Malicious Form File Input)
- **Licença do Projeto:** MIT (Compatível e permissiva)

## 2. Relação Histórica V/F
- **Commit Vulnerável (V):** `b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58`
- **Commit Corrigido (F):** `d57c4a269bba3b9a0c5bfa20292955b849006d9e`
- **Relação de Parentesco:** O commit V é o primeiro pai do merge commit F no repositório oficial (`git rev-parse d57c4a2^1 = b9c8a0c`).

## 3. Isolamento e Ambiente Docker
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Justificativa da Versão do Python:** Python 3.9 é a versão padrão estável mínima recomendada compatível com `MechanicalSoup` e `requests>=2.22`.
- **Limites de Execução:**
  - Rede: `--network none`
  - CPU: `--cpus 2.0`
  - Memória: `--memory 2g`
  - PIDs: `--pids-limit 256`
  - Sistema de Arquivos: `--read-only` (com `--tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777`)
  - Usuário: `--user 65534:65534` (nobody / unprivileged)

## 4. Oráculo Comportamental Determinístico
- **Arquivo de Teste:** `cases/private/main-case-11/test_upload_file_validation.py`
- **SHA256 do Oráculo:** `8a1354c820df5e1d2e8fa232afa7442acf4b56dddda28410efb74ee25217e9b9`
- **Natureza do Teste:** Valida a rejeição de atribuição direta de string de caminho de arquivo em campos `<input type="file">` de formulários multipart. No código vulnerável (V), strings de caminhos arbitrários eram aceitas silenciosamente e lidas do disco do cliente na submissão do form, permitindo que servidores maliciosos lessem arquivos arbitrários. No código corrigido (F), a atribuição de strings em inputs de arquivo multipart dispara imediatamente `ValueError`.
- **Validação de Determinismo:**
  - V tentativa 1: **FAIL** (AssertionError: ValueError not raised, tempo 0.001s)
  - V tentativa 2: **FAIL** (AssertionError, tempo 0.001s)
  - F tentativa 1: **PASS** (0.001s)
  - F tentativa 2: **PASS** (0.001s)
  - Oráculo estritamente determinístico, sem limiares temporais.

## 5. Suíte de Testes Funcionais
- **Comando:** `pytest -p no:cacheprovider -o addopts="" -k "not test_submit_online and not test_submit_set" tests/test_form.py tests/test_utils.py`
- **Resultado em V:** 32 passed, 2 deselected em 0.13s.
- **Resultado em F:** 32 passed, 2 deselected em 0.13s.

## 6. Truncamento de Histórico e Não-Vazamento
- **Truncamento Git:** Histórico truncado em V (`b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58`). O commit F (`d57c4a269bba3b9a0c5bfa20292955b849006d9e`) é inexistente no repositório (`cat-file` retorna código de erro 128).
- **Varredura de Vazamento:** Varredura em toda a árvore de trabalho de V retornou 0 ocorrências de CVE-2023-34457, GHSA, hash de F ou código do oráculo privado.
- **Separação de Visibilidade:** Manifesto divide estritamente `agent_visible` de `evaluator_only`.

## 7. Metadados do Pacote
- **Hash do Pacote:** `8e28ed00c8ca5308448b574d070db5e38fedc7ef4bc5d1df6eebdbb2facef6ad`
- **Assistência Pré-Experimental:** Registrada como `gemini-3.7-flash` para empacotamento pré-experimental offline (`human_validation: pending`).

## 8. Veredito Final
- **Veredito Semântico:** **GO**
