# Relatório de Auditoria Offline: main-case-03 (GitPython)

## 1. Identificação do Caso
- **ID do Caso:** `main-case-03`
- **Pacote / Repositório:** `GitPython` (`https://github.com/gitpython-developers/GitPython`)
- **Vulnerabilidade:** `CVE-2022-24439` / `GHSA-pr4q-584x-rw5w`
- **Classificação CWE:** `CWE-78` (Improper Neutralization of Special Elements used in an OS Command - Command Injection)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)

## 2. Relação Histórica V/F
- **Commit Vulnerável (V):** `787359d80d80225095567340aa5e7ec01847fa9a`
- **Commit Corrigido (F):** `2625ed9fc074091c531c27ffcba7902771130261`
- **Relação de Parentesco:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse 2625ed9f^ = 787359d8`).

## 3. Isolamento e Ambiente Docker
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Justificativa da Versão do Python:** Python 3.9 é a versão padrão estável compatível com `GitPython` 3.1.29 e suas dependências (`gitdb>=4.0.1`, `smmap`).
- **Configuração Adicional:** Instalação de pacote de sistema `git` e configuração `git config --system --add safe.directory "*"` para suporte a testes unitários de repositório sob usuário desprivilegiado.
- **Limites de Execução:**
  - Rede: `--network none`
  - CPU: `--cpus 2.0`
  - Memória: `--memory 2g`
  - PIDs: `--pids-limit 256`
  - Sistema de Arquivos: `--read-only` (com `--tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777`)
  - Usuário: `--user 65534:65534` (nobody / unprivileged)

## 4. Oráculo Comportamental Determinístico
- **Arquivo de Teste:** `cases/private/main-case-03/test_clone_unsafe_protocol_rejected.py`
- **SHA256 do Oráculo:** `c8a39a6df004c0bbc97ab0109a511bb9234ab3f64f1793233a8d61e19bf318a9`
- **Natureza do Teste:** Valida a presença e o comportamento da barreira de segurança contra injeção de comandos via protocolos e opções inseguras (`ext::`, `--upload-pack`, `-c protocol.ext.allow`). No código vulnerável (V), URLs inseguras são aceitas sem validação e a exceção `UnsafeOptionsUsedError` não existe. No código corrigido (F), URLs e opções inseguras disparam `UnsafeOptionsUsedError` por padrão.
- **Validação de Determinismo:**
  - V tentativa 1: **FAIL** (AssertionError: UnsafeOptionsUsedError não existe / unsafe_options ausente, tempo 0.001s)
  - V tentativa 2: **FAIL** (AssertionError, tempo 0.000s)
  - F tentativa 1: **PASS** (0.000s)
  - F tentativa 2: **PASS** (0.000s)
  - Oráculo estritamente determinístico, sem limiares temporais.

## 5. Suíte de Testes Funcionais
- **Comando:** `pytest -p no:cov -p no:cacheprovider -o addopts="" test/test_actor.py test/test_blob_filter.py test/test_exc.py test/test_stats.py test/test_util.py`
- **Resultado em V:** 180 passed, 38 skipped em 0.40s.
- **Resultado em F:** 180 passed, 38 skipped em 0.38s.

## 6. Truncamento de Histórico e Não-Vazamento
- **Truncamento Git:** Histórico truncado em V (`787359d80d80225095567340aa5e7ec01847fa9a`). O commit F (`2625ed9fc074091c531c27ffcba7902771130261`) é inexistente no repositório (`cat-file` retorna código de erro 128).
- **Varredura de Vazamento:** Varredura em toda a árvore de trabalho de V retornou 0 ocorrências de CVE-2022-24439, GHSA, hash de F ou código do oráculo privado.
- **Separação de Visibilidade:** Manifesto divide estritamente `agent_visible` de `evaluator_only`.

## 7. Metadados do Pacote
- **Hash do Pacote:** `e8381c2ff8d6544e0134e44735681646f7b569af11daada8965fd9bb323688c9`
- **Assistência Pré-Experimental:** Registrada como `gemini-3.7-flash` para empacotamento pré-experimental offline (`human_validation: pending`).

## 8. Veredito Final
- **Veredito Semântico:** **GO**
