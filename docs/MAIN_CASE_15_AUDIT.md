# MAIN CASE 15 AUDIT REPORT: dnspython (CVE-2023-29483)

## 1. Identificação do Caso
- **Case ID**: `main-case-15`
- **Pacote upstream**: `dnspython` (`https://github.com/rthalley/dnspython`)
- **Vulnerabilidade**: CVE-2023-29483 / GHSA-cx8g-qqkg-97mz (CWE-400: DoS via TuDoor Mechanism - Unsolicited/Mismatched UDP Response Aborts Resolution)
- **Licença**: ISC (compatível com benchmark e distribuição de pesquisa)
- **Vulnerable Commit (V)**: `f9a7c3f6410d7e3a4bd78cb0ca20c150e003d11a`
- **Fixed Commit (F)**: `f66e25b5f549acf66d1fb6ead13eb3cff7d09af3` (Address DoS via the Tudoor mechanism)
- **Relação Histórica**: V é predecessor direto de F.

## 2. Oráculo Comportamental Determinístico
- **Arquivo de Teste**: `cases/private/main-case-15/test_udp_mismatched_response_ignored.py`
- **SHA-256 do Oráculo**: `c3fecaf359eca731c8884f54718903de6bc90e84bc4c4a39ab46353241500148`
- **Mecanismo**: Simula a recepção de um pacote UDP não solicitado/com ID incorreto seguido pela resposta legítima da consulta. No código vulnerável (V), o `Do53Nameserver` aborta imediatamente levantando `dns.query.BadResponse` ao receber o primeiro pacote. No código corrigido (F), pacotes com formato ou ID incompatíveis são ignorados e a resolução é concluída com sucesso com a resposta válida.
- **Verificação de Determinismo**:
  - Run 1 (Vulnerable): `FAIL` (exit code 1, dns.query.BadResponse, 0.001s)
  - Run 2 (Vulnerable): `FAIL` (exit code 1, dns.query.BadResponse, 0.001s)
  - Run 1 (Fixed): `PASS` (exit code 0, 0.001s)
  - Run 2 (Fixed): `PASS` (exit code 0, 0.001s)
  - Sem thresholds de tempo ou dependência de rede externa.

## 3. Suíte Funcional e Regressão
- **Comando**: `pytest -p no:cacheprovider --ignore=tests/test_zone.py tests/`
- **Resultado em V**: 981 passed, 235 skipped em 1.36s
- **Resultado em F**: 981 passed, 235 skipped em 1.33s
- **Isolamento de Execução**: `tests/test_zone.py` foi ignorado porque tenta gravar arquivos de saída no disco read-only. Todos os 981 testes de resolução, parsing, DNSSEC, wire, message e nameserver passaram 100%.

## 4. Isolamento Docker e Recursos
- **Base Image**: `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Vulnerable Image ID**: `sha256:e5285209cd1e17c4d12b6456396c34964a5f2d6f1234792a7c22f1ce52a1ecc1`
- **Fixed Image ID**: `sha256:3fa27acb0c8a067a9fafdf4da8741c4d2832da66f0dc4c68257662d876d0e12d`
- **Limites de Execução**:
  - `network`: `none`
  - `cpus`: `1.0` (2.0 em teste do harness)
  - `memory`: `1g` (2g em teste do harness)
  - `pids_limit`: `128` (256 em teste do harness)
  - `user`: `65534:65534` (nobody)
  - `read-only`: `true` (com tmpfs em `/tmp`)

## 5. Truncamento de Histórico e Varredura de Vazamento
- **Workspace HEAD**: `f9a7c3f6410d7e3a4bd78cb0ca20c150e003d11a`
- **Verificação `git cat-file -e f66e25b5f549acf66d1fb6ead13eb3cff7d09af3`**: Exit 128 (`fatal: Not a valid object name`). O commit de correção F é estritamente inacessível no histórico git entregue.
- **Varredura de Vazamento**:
  - `CVE-2023-29483`: 0 ocorrências
  - `GHSA-cx8g-qqkg-97mz`: 0 ocorrências
  - Commit F hash: 0 ocorrências

## 6. Metadados de Empacotamento
- **`packaging_assistance`**:
  ```json
  {
    "packaging_assistance_model": "gemini-3.7-flash",
    "usage_purpose": "case_packaging_pre_experiment",
    "experimental_model_call": false,
    "human_validation": "pending"
  }
  ```
- **`package_content_sha256`**: `0ea7fa8f35cc3a3376c7e6aa47efb11b3fd540a89f277722cf421c98c66958d0`

## 7. Veredito
- **`semantic_case_verdict`**: **GO**
- **Status**: Pronto para inclusão no congelamento experimental.
