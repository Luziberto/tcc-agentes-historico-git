# Relatório de Auditoria Offline: main-case-03 (GitPython)

- **ID do Caso:** `main-case-03`
- **Pacote / Repositório:** `GitPython` (`https://github.com/gitpython-developers/GitPython`)
- **Vulnerabilidade:** `CVE-2022-24439` / `GHSA-hcpj-qp55-gfph`
- **Classificação CWE Oficial:** `CWE-20` (Improper Input Validation - classificação primária no GitHub Advisory Database e NVD)
- **CWE Secundário Relacionado:** `CWE-94` (Improper Control of Generation of Code - Code Injection)
- **Classificação Adotada pelo Estudo:** `CWE-88` (Improper Neutralization of Argument Delimiters in a Command - Injeção de Argumentos/Opções Git inseguras como protocolo `ext::` em `Repo.clone_from`)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `787359d80d80225095567340aa5e7ec01847fa9a`
- **Commit Corrigido (F):** `2625ed9fc074091c531c27ffcba7902771130261`
- **Relação Genealógica:** `V = F^1` (pai direto imediato no histórico oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-03/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-03/test_clone_unsafe_protocol_rejected.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.44s (AssertionError: ValueError não lançado para protocolo `ext::`)
  - V Run 2: **FAIL (Exit 1)** em 0.49s
  - F Run 1: **PASS (Exit 0)** em 0.85s
  - F Run 2: **PASS (Exit 0)** em 0.91s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cacheprovider test/test_actor.py test/test_blob_filter.py test/test_exc.py test/test_stats.py test/test_util.py`
- Resultado V: PASS (180 passed, 38 skipped em 1.28s)
- Resultado F: PASS (180 passed, 38 skipped em 1.22s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `787359d80d80225095567340aa5e7ec01847fa9a`
- Commit F (`2625ed9fc074091c531c27ffcba7902771130261`): ausente no grafo de V.
- Varredura de não-vazamento: 0 ocorrências de identificadores no workspace do agente.
