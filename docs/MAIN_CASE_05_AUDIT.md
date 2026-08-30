# Relatório de Auditoria Offline: main-case-05 (Werkzeug)

- **ID do Caso:** `main-case-05`
- **Pacote / Repositório:** `Werkzeug` (`https://github.com/pallets/werkzeug`)
- **Vulnerabilidade:** `CVE-2023-23934` / `GHSA-px8h-6qxv-m22q`
- **Classificação CWE Oficial:** `CWE-20` (Improper Input Validation - classificação oficial no GitHub Advisory Database e NVD)
- **Relação com Conflito Semântico:** O advisory e o NVD atribuem CWE-20; a natureza específica da falha decorre de um conflito de interpretação/normalização de chave (CWE-436) na função `parse_cookie`, onde um cookie sem nome prefixado por `=` (ex: `=__Host-user=attacker`) sobrescrevia indevidamente cookies seguros de escopo restrito (`__Host-` e `__Secure-`).
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia Detalhada
- **Commit Vulnerável (V):** `7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5`
- **Commit Corrigido Usado no Pacote (F):** `8c2b4b82d0cade0d37e6a88e2cd2413878e8ebd4` (commit linear da correção de segurança, pai direto = V).
- **Commit de Merge no Advisory Oficial:** `cf275f42acad1b5950c50ffe8ef58fe62cdce028` (`Merge: 7c7ce5cb 8c2b4b82`).
- **Demostração de Equivalência Matemática:**
  - `git diff 7c7ce5cb 8c2b4b82 | git patch-id` => `7ea37278ce0569e0bca1bb66f2b9d60e1c05bb45`
  - `git diff 7c7ce5cb cf275f42 | git patch-id` => `7ea37278ce0569e0bca1bb66f2b9d60e1c05bb45`
  - Tree SHA de `8c2b4b82^{tree}` = `8ac9f248a25b93ac99221b513fa5c7304ab7fc0b`
  - Tree SHA de `cf275f42^{tree}` = `8ac9f248a25b93ac99221b513fa5c7304ab7fc0b`
  - Conclusão: `8c2b4b82` e `cf275f42` possuem **100% de equivalência exata de árvore e patch**, sendo `8c2b4b82` o commit linear mais limpo para empacotamento.

## 2. Mecanismo da Vulnerabilidade
- No código vulnerável (V), cookies sem nome prefixados por sinal de igual (ex: `=__Host-user=attacker`) tinham o sinal de igual removido indevidamente na normalização, fazendo com que o cookie resultante tivesse nome `__Host-user`, sobrescrevendo cookies seguros de escopo restrito (`__Host-` e `__Secure-`).
- No código corrigido (F), sinais de igual iniciais não são removidos, preservando nomes vazios ou rejeitando chaves inválidas.

## 3. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-05/CANONICAL_PREFLIGHT.json`)

## 4. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-05/test_cookie_parsing_leading_equal.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.48s (AssertionError: cookie `__Host-session` indevidamente sobrescrito por `=__Host-session=evil`)
  - V Run 2: **FAIL (Exit 1)** em 0.44s
  - F Run 1: **PASS (Exit 0)** em 0.47s
  - F Run 2: **PASS (Exit 0)** em 0.40s

## 5. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest --noconftest -p no:cacheprovider tests/test_http.py tests/test_formparser.py tests/sansio/`
- Resultado V: PASS (110 passed em 0.50s)
- Resultado F: PASS (110 passed em 0.53s)

## 6. Truncamento Git e Não-Vazamento
- HEAD em V: `7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5`
- Commit F: ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA ou commit F no workspace de V.
