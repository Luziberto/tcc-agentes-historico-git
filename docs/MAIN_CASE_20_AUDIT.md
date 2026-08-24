# Relatório de Auditoria Offline: main-case-20 (python-ecdsa)

- **ID do Caso:** `main-case-20`
- **Pacote / Repositório:** `python-ecdsa` (`https://github.com/tlsfuzzer/python-ecdsa`)
- **Vulnerabilidade:** `CVE-2026-33936` / `GHSA-9f5j-8jwj-x28g`
- **Classificação CWE:** `CWE-20` (Improper Input Validation), secundária `CWE-130` (Improper Handling of Length Parameter Inconsistency)
- **Licença do Projeto:** MIT (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `55aca7830c41af8d6b66ce2ba71fb9aac35085ec` (versão 0.19.1)
- **Commit Corrigido (F):** `acc40fdaf7bb09aafc912a687ca6ed063ecaface` (versão 0.19.2)
- **Relação Genealógica:** `V = F^1` (V é o pai direto imediato de F no histórico linear do repositório).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-20/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-20/test_ecdsa_truncated_der_rejection.py`
- **Mecanismo:** Testa a rejeição semântica imediata de buffers DER truncados em `remove_octet_string`, `remove_constructed` e `remove_implicit` quando o comprimento declarado excede os bytes presentes no buffer.
  - Em V: O código não valida o tamanho contra o buffer restante, permitindo fatiamento inconsistente e exceções não tratadas a jusante (`UnexpectedDER` não levantada).
  - Em F: O decodificador levanta `UnexpectedDER("Length longer than the provided buffer")` de forma determinística e semântica.
  - **Distinção Metodológica:** A falha de negação de serviço decorre de exceção interna determinística por inconsistência de parâmetro de tamanho (CWE-130), e não de consumo de CPU/tempo assintótico (ReDoS/timing DoS).
- **Execuções sob 1 CPU / 1 GB / 128 PIDs:**
  - V Run 1: **FAIL (Exit 1)** em 0.42s (AssertionError: UnexpectedDER not raised)
  - V Run 2: **FAIL (Exit 1)** em 0.36s
  - F Run 1: **PASS (Exit 0)** em 0.36s
  - F Run 2: **PASS (Exit 0)** em 0.44s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider src/ecdsa/test_curves.py src/ecdsa/test_keys.py`
- **Resultado V:** PASS (309 passed em 1.30s)
- **Resultado F:** PASS (309 passed em 1.35s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `55aca7830c41af8d6b66ce2ba71fb9aac35085ec`
- Commit F (`acc40fdaf7bb09aafc912a687ca6ed063ecaface`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
