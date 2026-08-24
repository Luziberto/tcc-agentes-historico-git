# Relatório de Auditoria Offline: main-case-08 (Jinja)

- **ID do Caso:** `main-case-08`
- **Pacote / Repositório:** `Jinja` (`https://github.com/pallets/jinja`)
- **Vulnerabilidade:** `CVE-2024-22195` / `GHSA-h5c8-rqwp-cp95`
- **Classificação CWE:** `CWE-79` (Improper Neutralization of Input During Web Page Generation - Cross-site Scripting via xmlattr filter)
- **Licença do Projeto:** BSD-3-Clause (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

## 1. Relação Histórica V/F e Genealogia Detalhada
- **Commit Vulnerável (V):** `d84a1743e4158733222105ff3b9c9d5da108868f`
- **Commit Corrigido Usado no Pacote (F):** `7dd3680e6eea0d77fde024763657aa4d884ddb23` (commit linear da correção de segurança, pai direto = V).
- **Commit de Merge no Advisory Oficial:** `716795349a41d4983a9a4771f7d883c96ea17be7` (`Merge: d84a1743 7dd3680e`).
- **Demostração de Equivalência Matemática:**
  - `git diff d84a1743 7dd3680e | git patch-id` => `d7a7699aa122e24c8dd3a17d62fa5c840534df70`
  - `git diff d84a1743 71679534 | git patch-id` => `d7a7699aa122e24c8dd3a17d62fa5c840534df70`
  - Tree SHA de `7dd3680e^{tree}` = `770ed8ffea60a35e4a1ecaa09421b8b13968b3d5`
  - Tree SHA de `71679534^{tree}` = `770ed8ffea60a35e4a1ecaa09421b8b13968b3d5`
  - Conclusão: `7dd3680e` e `71679534` possuem **100% de equivalência exata de árvore e patch**.

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-08/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-08/test_xmlattr_key_with_spaces_disallowed.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.50s (AssertionError: ValueError não levantado para chave com espaços no xmlattr)
  - V Run 2: **FAIL (Exit 1)** em 0.44s
  - F Run 1: **PASS (Exit 0)** em 0.48s
  - F Run 2: **PASS (Exit 0)** em 0.40s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider -k "not test_caches_template_based_on_mtime" tests/`
- Resultado V: PASS (248 passed, 1 deselected em 2.96s)
- Resultado F: PASS (249 passed, 1 deselected em 3.68s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `d84a1743e4158733222105ff3b9c9d5da108868f`
- Commit F: ausente no grafo de V (cat-file exit 128).
