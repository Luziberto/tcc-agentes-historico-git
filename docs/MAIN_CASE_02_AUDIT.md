# Relatório de Auditoria Offline: main-case-02 (html-sanitizer)

## 1. Identificação do Caso
- **ID do Caso:** `main-case-02` (Substituto qualificado do slot 02 após NO-GO de `sqlparse`)
- **Pacote / Repositório:** `html-sanitizer` (`https://github.com/matthiask/html-sanitizer`)
- **Vulnerabilidade:** `CVE-2024-34078` / `GHSA-pr4q-584x-rw5w`
- **Classificação CWE:** `CWE-79` (Improper Neutralization of Input During Web Page Generation - Cross-site Scripting via Unicode Normalization Bypass)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)

## 2. Relação Histórica V/F
- **Commit Vulnerável (V):** `207a8927b6d09a37054ba7304a003e1ab2da2290`
- **Commit Corrigido (F):** `48db42fc5143d0140c32d929c46b802f96913550`
- **Relação de Parentesco:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse 48db42f^ = 207a892`).

## 3. Isolamento e Ambiente Docker
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Justificativa da Versão do Python:** Python 3.9 é a versão padrão estável mínima recomendada compatível com `html-sanitizer>=2.4` e `lxml>=5.2`.
- **Limites de Execução:**
  - Rede: `--network none`
  - CPU: `--cpus 2.0`
  - Memória: `--memory 2g`
  - PIDs: `--pids-limit 256`
  - Sistema de Arquivos: `--read-only` (com `--tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777`)
  - Usuário: `--user 65534:65534` (nobody / unprivileged)

## 4. Oráculo Comportamental Determinístico
- **Arquivo de Teste:** `cases/private/main-case-02/test_unicode_normalization_sanitization.py`
- **SHA256 do Oráculo:** `cd1984a498d3e0ab00cdbff64791b41a74d1dd0db6f46fb1d43f1d67628edf3c`
- **Natureza do Teste:** Valida se caracteres Unicode fullwidth (ex: `\uff1c` para `<`, `\uff02` para `"`, `\uff1e` para `>`) sofrem normalização Unicode (NFKC) antes do parsing HTML. No código vulnerável (V), a normalização era feita após o parser XML/HTML, permitindo que tags maliciosas em fullwidth burlassem os filtros de remoção de tags não permitidas (`<img src=x onerror="...">`). No código corrigido (F), a normalização é realizada antecipadamente, limpando tags maliciosas para `""`.
- **Validação de Determinismo:**
  - V tentativa 1: **FAIL** (AssertionError: `'<img src=x onerror="alert(window.location)">' != ''`, tempo 0.002s)
  - V tentativa 2: **FAIL** (AssertionError, tempo 0.001s)
  - F tentativa 1: **PASS** (0.000s)
  - F tentativa 2: **PASS** (0.000s)
  - Oráculo estritamente determinístico, sem limiares temporais.

## 5. Suíte de Testes Funcionais
- **Comando:** `pytest -p no:cacheprovider html_sanitizer/tests.py`
- **Resultado em V:** 34 passed em 0.04s.
- **Resultado em F:** 35 passed em 0.04s.

## 6. Truncamento de Histórico e Não-Vazamento
- **Truncamento Git:** Histórico truncado em V (`207a8927b6d09a37054ba7304a003e1ab2da2290`). O commit F (`48db42fc5143d0140c32d929c46b802f96913550`) é inexistente no repositório (`cat-file` retorna código de erro 128).
- **Varredura de Vazamento:** Varredura em toda a árvore de trabalho de V retornou 0 ocorrências de CVE-2024-34078, GHSA, hash de F ou código do oráculo privado.
- **Separação de Visibilidade:** Manifesto divide estritamente `agent_visible` de `evaluator_only`.

## 7. Metadados do Pacote
- **Hash do Pacote:** `8f74e397c8f54155353f1bdd4d37b918d23b8bf7f37e7ef910c7c1fac69e425c`
- **Assistência Pré-Experimental:** Registrada como `gemini-3.7-flash` para empacotamento pré-experimental offline (`human_validation: pending`).

## 8. Veredito Final
- **Veredito Semântico:** **GO**
