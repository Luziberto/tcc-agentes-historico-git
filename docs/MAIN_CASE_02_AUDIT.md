# Relatório de Auditoria Offline: main-case-02 (html-sanitizer)

- **ID do Caso:** `main-case-02` (Substituto qualificado do slot 02 após NO-GO de `sqlparse`)
- **Pacote / Repositório:** `html-sanitizer` (`https://github.com/matthiask/html-sanitizer`)
- **Vulnerabilidade:** `CVE-2024-34078` / `GHSA-wvhx-q427-fgh3`
- **Classificação CWE:** `CWE-79` (Improper Neutralization of Input During Web Page Generation - Cross-site Scripting)*
- **Nota Metodológica de CWE:** *Atribuição metodológica pelo presente estudo com base no mecanismo da vulnerabilidade (Unicode normalization bypass permitindo XSS); o advisory primário não declara taxonomia CWE explícita.*
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: false`, `freeze_review_status: pending_human_validation`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `207a8927b6d09a37054ba7304a003e1ab2da2290`
- **Commit Corrigido (F):** `48db42fc5143d0140c32d929c46b802f96913550`
- **Relação Genealógica:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse 48db42f^ = 207a892`).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites de Validação Prévia:** `2 CPU / 2 GB / 256 PIDs` (preservados documentalmente)
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-02/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-02/test_unicode_normalization_sanitization.py`
- Execuções sob 1 CPU / 1 GB / 128 PIDs:
  - V Run 1: **FAIL (Exit 1)** em 0.83s (AssertionError: `<img src=x onerror="...">` não sanitizado)
  - V Run 2: **FAIL (Exit 1)** em 0.79s
  - F Run 1: **PASS (Exit 0)** em 0.52s
  - F Run 2: **PASS (Exit 0)** em 0.33s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -p no:cacheprovider html_sanitizer/tests.py`
- Resultado V: PASS (34 passed em 0.56s)
- Resultado F: PASS (35 passed em 0.55s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `207a8927b6d09a37054ba7304a003e1ab2da2290`
- Commit F (`48db42fc5143d0140c32d929c46b802f96913550`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
