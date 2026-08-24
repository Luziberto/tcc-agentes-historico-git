# Relatório de Auditoria Offline: main-case-14 (flask-cors)

- **ID do Caso:** `main-case-14` (Substituto qualificado do slot 14 após NO-GO de `python-multipart`)
- **Pacote / Repositório:** `flask-cors` (`https://github.com/corydolphin/flask-cors`)
- **Vulnerabilidade:** `CVE-2024-6844` / `GHSA-8vgw-p6qm-5gr7`
- **Classificação CWE:** `CWE-346` (Origin Validation Error - CORS Path Regex Mismatch due to unquote_plus)
- **Licença do Projeto:** MIT (Compatível)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

## 1. Relação Histórica V/F
- **Commit Vulnerável (V):** `e970988bea563e05e8b8f53fa7bcc134b5bf5c5f`
- **Commit Corrigido (F):** `35d875319621bd129a38b2b823abf4a2f6cda536`
- **Relação Genealógica:** `V = F^1` (pai direto no repositório oficial).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-14/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-14/test_cors_plus_path_unquote.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.63s (AssertionError: cabeçalho Access-Control-Allow-Origin não configurado para rota com `+`)
  - V Run 2: **FAIL (Exit 1)** em 0.62s
  - F Run 1: **PASS (Exit 0)** em 0.57s
  - F Run 2: **PASS (Exit 0)** em 0.65s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider`
- Resultado V: PASS (39 passed em 1.23s)
- Resultado F: PASS (40 passed em 1.27s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `e970988bea563e05e8b8f53fa7bcc134b5bf5c5f`
- Commit F: ausente no grafo de V (cat-file exit 128).
