# Relatório de Auditoria Offline: main-case-04 (jwcrypto)

- **ID do Caso:** `main-case-04`
- **Pacote / Repositório:** `jwcrypto` (`https://github.com/latchset/jwcrypto`)
- **Vulnerabilidade:** `CVE-2022-3102` / `GHSA-gwp4-mcv4-w95j`
- **Classificação CWE:** `CWE-345` (Insufficient Verification of Data Authenticity - Token Type Confusion)*
- **Nota Metodológica de CWE:** *Atribuição metodológica pelo presente estudo com base no mecanismo da vulnerabilidade (confusão entre token criptografado JWE e assinado JWS); o advisory primário não declara taxonomia CWE explícita.*
- **Licença do Projeto:** LGPL-3.0-or-later (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `5a13cfc6b79f75c3194343c73e00a1fd25370d57`
- **Commit Corrigido (F):** `f4e912f83cb578e2cd47f8a9398bf15f680bf558`
- **Relação Genealógica:** `V = F^1` (pai direto imediato no repositório oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `1 CPU / 1 GB / 128 PIDs` (esclarecimento: menção a 2 CPU em rascunho anterior foi substituída)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-04/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-04/test_jwt_unexpected_type_rejected.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.47s (AssertionError: JWException não lançado para confusão de tipo de token)
  - V Run 2: **FAIL (Exit 1)** em 0.48s
  - F Run 1: **PASS (Exit 0)** em 0.41s
  - F Run 2: **PASS (Exit 0)** em 0.40s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider jwcrypto/`
- Resultado V: PASS (37 passed em 2.93s)
- Resultado F: PASS (37 passed em 2.60s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `5a13cfc6b79f75c3194343c73e00a1fd25370d57`
- Commit F (`f4e912f83cb578e2cd47f8a9398bf15f680bf558`): ausente no grafo de V.
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA ou código do oráculo.
