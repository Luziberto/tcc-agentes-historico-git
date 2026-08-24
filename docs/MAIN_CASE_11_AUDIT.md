# Relatório de Auditoria Offline: main-case-11 (MechanicalSoup)

- **ID do Caso:** `main-case-11` (Substituto qualificado do slot 11 após NO-GO de `tornado`)
- **Pacote / Repositório:** `MechanicalSoup` (`https://github.com/MechanicalSoup/MechanicalSoup`)
- **Vulnerabilidade:** `CVE-2023-34457` / `GHSA-x45c-jwh6-2586`
- **Classificação CWE:** `CWE-20` (Improper Input Validation - Arbitrary Local File Disclosure via File Input String)
- **Licença do Projeto:** MIT (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58`
- **Commit Corrigido (F):** `d57c4a269bba3b9a0c5bfa20292955b849006d9e`
- **Relação Genealógica:** `V = F^1` (pai direto no histórico oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-11/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-11/test_upload_file_validation.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.63s (AssertionError: ValueError não lançado para atribuição de string de arquivo)
  - V Run 2: **FAIL (Exit 1)** em 0.58s
  - F Run 1: **PASS (Exit 0)** em 0.44s
  - F Run 2: **PASS (Exit 0)** em 0.43s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider -o addopts="" -k "not test_submit_online and not test_submit_set" tests/test_form.py tests/test_utils.py`
- Resultado V: PASS (30 passed, 2 deselected em 0.70s)
- Resultado F: PASS (30 passed, 2 deselected em 0.71s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `b9c8a0c48e44d70b9128a8e0befa3a50df0e4b58`
- Commit F: ausente no grafo de V (cat-file exit 128).
