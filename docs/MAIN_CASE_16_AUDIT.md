# Relatório de Auditoria Offline: main-case-16 (Authlib)

- **ID do Caso:** `main-case-16`
- **Pacote / Repositório:** `Authlib` (`https://github.com/lepture/authlib`)
- **Vulnerabilidade:** `CVE-2026-28498` / `GHSA-m344-f55w-2m6j`
- **Classificação CWE:** `CWE-354` (Improper Validation of Integrity Check Value), secundária `CWE-573` (Improper Following of Specification by Handling of Technical Data)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `1b0a1d988842bff7347c4ec0a70e45c3ba55504e` (versão 1.6.8)
- **Commit Corrigido (F):** `b9bb2b25bf8b7e01512d847a95c1749646eaa72b` (versão 1.6.9)
- **Relação Genealógica:** `V = F^1` (V é o pai direto imediato de F no histórico linear do repositório).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-16/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-16/test_authlib_oidc_hash_fail_close.py`
- **Mecanismo:** Exercita a API pública de validação de claims OIDC (`CodeIDToken` e `HybridIDToken`) através de `claims.validate(1000)` com algoritmo não suportado/inválido (`alg: "HS222"`).
  - Em V: A validação falha aberta (`_verify_hash` retorna `True`), aceitando o token forjado sem levantar exceção.
  - Em F: A validação falha fechada (`_verify_hash` retorna `False`), levantando `InvalidClaimError`.
- **Execuções sob 1 CPU / 1 GB / 128 PIDs:**
  - V Run 1: **FAIL (Exit 1)** em 0.34s (AssertionError: InvalidClaimError not raised)
  - V Run 2: **FAIL (Exit 1)** em 0.35s
  - F Run 1: **PASS (Exit 0)** em 0.32s
  - F Run 2: **PASS (Exit 0)** em 0.34s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/core/test_oidc/ tests/core/test_oauth2/`
- **Resultado V:** PASS (119 passed em 0.81s)
- **Resultado F:** PASS (119 passed em 0.85s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `1b0a1d988842bff7347c4ec0a70e45c3ba55504e`
- Commit F (`b9bb2b25bf8b7e01512d847a95c1749646eaa72b`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
