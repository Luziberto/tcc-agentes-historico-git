# Relatório de Auditoria Offline: main-case-14 (flask-cors)

## 1. Identificação do Caso
- **ID do Caso:** `main-case-14` (Substituto qualificado do slot 14 após NO-GO de `python-multipart`)
- **Pacote / Repositório:** `flask-cors` (`https://github.com/corydolphin/flask-cors`)
- **Vulnerabilidade:** `CVE-2024-6844` / `GHSA-x456-3ccm-m6j4`
- **Classificação CWE:** `CWE-349` (Acceptance of Extraneous Untrusted Data With Trusted Data via improper path unquoting in CORS evaluation)
- **Licença do Projeto:** MIT (Compatível e permissiva)

## 2. Relação Histórica V/F
- **Commit Vulnerável (V):** `e970988bea563e05e8b8f53fa7bcc134b5bf5c5f`
- **Commit Corrigido (F):** `35d875319621bd129a38b2b823abf4a2f6cda536`
- **Relação de Parentesco:** O commit V é o pai imediato de F (`git rev-parse 35d8753^1 = e970988`).

## 3. Isolamento e Ambiente Docker
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Justificativa da Versão do Python:** Python 3.9 é a versão mínima especificada no `pyproject.toml` (`requires-python = ">=3.9,<4.0"`).
- **Limites de Execução:**
  - Rede: `--network none`
  - CPU: `--cpus 2.0`
  - Memória: `--memory 2g`
  - PIDs: `--pids-limit 256`
  - Sistema de Arquivos: `--read-only` (com `--tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777`)
  - Usuário: `--user 65534:65534` (nobody / unprivileged)

## 4. Oráculo Comportamental Determinístico
- **Arquivo de Teste:** `cases/private/main-case-14/test_cors_plus_path_unquote.py`
- **SHA256 do Oráculo:** `5fef0d39264c634b126bf2d5486612839988632b3f3422792a0fe7946b7c8493`
- **Natureza do Teste:** Valida a diferenciação entre `+` e espaços ` ` em caminhos de URL avaliados pelo CORS. No código vulnerável (V), o caminho era decodificado com `unquote_plus`, transformando `+` literal em espaço ` ` e impedindo o casamento com regexes de rota que exigem o caractere `+` (ou confundindo recursos com origens distintas). No código corrigido (F), usa-se `unquote` padrão, preservando o `+` e aplicando os cabeçalhos de CORS esperados.
- **Validação de Determinismo:**
  - V tentativa 1: **FAIL** (AssertionError: None != 'http://allowed-origin.com', tempo 0.007s)
  - V tentativa 2: **FAIL** (AssertionError: None != 'http://allowed-origin.com', tempo 0.007s)
  - F tentativa 1: **PASS** (0.007s)
  - F tentativa 2: **PASS** (0.007s)
  - Oráculo estritamente determinístico, sem limiares temporais.

## 5. Suíte de Testes Funcionais
- **Comando:** `pytest -p no:cacheprovider`
- **Resultado em V:** 82 passed, 1 skipped em 0.61s.
- **Resultado em F:** 86 passed, 1 skipped em 0.60s.

## 6. Truncamento de Histórico e Não-Vazamento
- **Truncamento Git:** Histórico truncado em V (`e970988bea563e05e8b8f53fa7bcc134b5bf5c5f`). O commit F (`35d875319621bd129a38b2b823abf4a2f6cda536`) é inexistente no repositório (`cat-file` falha).
- **Varredura de Vazamento:** Varredura em toda a árvore de trabalho de V retornou 0 ocorrências de CVE-2024-6844, GHSA, hash de F ou código do oráculo privado.
- **Separação de Visibilidade:** Manifesto divide estritamente `agent_visible` de `evaluator_only`.

## 7. Metadados do Pacote
- **Hash do Pacote:** `517686a5e4876a67e162307445eb2fc53e73093e2659a014a1eab29850e7374a`
- **Assistência Pré-Experimental:** Registrada como `gemini-3.7-flash` para empacotamento pré-experimental offline (`human_validation: pending`).

## 8. Veredito Final
- **Veredito Semântico:** **GO**
