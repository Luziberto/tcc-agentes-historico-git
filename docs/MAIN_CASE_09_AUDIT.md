# MAIN CASE 09 AUDIT REPORT: waitress (CVE-2024-49768)

## 1. Identificação do Caso
- **Case ID**: `main-case-09`
- **Pacote upstream**: `waitress` (`https://github.com/Pylons/waitress`)
- **Vulnerabilidade**: CVE-2024-49768 / GHSA-3f84-cmd9-kw8x (CWE-444: HTTP Request / Response Smuggling via Pipelined Data on Bad Request)
- **Licença**: ZPL-2.1 (Zope Public License 2.1 - compatível com benchmark e distribuição de pesquisa)
- **Vulnerable Commit (V)**: `8aaeb4952506aad92b84340f0f76bcaae0ec7a10` (Tag v3.0.1)
- **Fixed Commit (F)**: `cba1570535e9f85c184e9c5db2cf47cf5a8406f3` (Fix for CVE-2024-49768)
- **Relação Histórica**: V é predecessor direto de F.

## 2. Oráculo Comportamental Determinístico
- **Arquivo de Teste**: `cases/private/main-case-09/test_lookahead_bad_request_drop_pipelined_data.py`
- **SHA-256 do Oráculo**: `5079b86b406bf6f8591b559fc533bb12b7dd231058c0d778bf3983d5aae27ad7`
- **Mecanismo**: Simula socket HTTP enviando requisição inválida seguida de uma segunda requisição pipelined. No código vulnerável (V), o canal enfileira a segunda requisição mesmo com `close_when_flushed` ativado (`len(channel.requests) == 1`). No código corrigido (F), dados pipelined em conexão sendo encerrada são descartados (`len(channel.requests) == 0`).
- **Verificação de Determinismo**:
  - Run 1 (Vulnerable): `FAIL` (exit code 1, AssertionError: 1 != 0, 0.002s)
  - Run 2 (Vulnerable): `FAIL` (exit code 1, AssertionError: 1 != 0, 0.002s)
  - Run 1 (Fixed): `PASS` (exit code 0, 0.003s)
  - Run 2 (Fixed): `PASS` (exit code 0, 0.002s)
  - Sem thresholds de tempo ou dependência de rede externa.

## 3. Suíte Funcional e Regressão
- **Comando**: `pytest -o addopts="" -p no:cacheprovider --ignore=tests/test_wasyncore.py tests/`
- **Resultado em V**: 660 passed, 2 warnings em 6.92s
- **Resultado em F**: 661 passed, 2 warnings em 7.01s
- **Isolamento de Execução**: `tests/test_wasyncore.py` foi desmarcado por tentar criar sockets UNIX temporários no filesystem read-only. Toda a suíte de protocolo HTTP, parsing, channel, buffers e proxy headers rodou e passou 100%.

## 4. Isolamento Docker e Recursos
- **Base Image**: `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Vulnerable Image ID**: `sha256:148f670f6421bf3828d40a87005d01d0291934017e0bcbb75b7d077bfae0a89a`
- **Fixed Image ID**: `sha256:7782e8653fd3ae569aaf231a97654be880c9766847c381ceb574d22781ace246`
- **Limites de Execução**:
  - `network`: `none`
  - `cpus`: `1.0` (2.0 em teste do harness)
  - `memory`: `1g` (2g em teste do harness)
  - `pids_limit`: `128` (256 em teste do harness)
  - `user`: `65534:65534` (nobody)
  - `read-only`: `true` (com tmpfs em `/tmp`)

## 5. Truncamento de Histórico e Varredura de Vazamento
- **Workspace HEAD**: `8aaeb4952506aad92b84340f0f76bcaae0ec7a10`
- **Verificação `git cat-file -e cba1570535e9f85c184e9c5db2cf47cf5a8406f3`**: Exit 128 (`fatal: Not a valid object name`). O commit de correção F é estritamente inacessível no histórico git entregue.
- **Varredura de Vazamento**:
  - `CVE-2024-49768`: 0 ocorrências
  - `GHSA-3f84-cmd9-kw8x`: 0 ocorrências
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
- **`package_content_sha256`**: `c0765406b0e7b97073c579a708069546ddd81115701a251e8bc825def2840143`

## 7. Veredito
- **`semantic_case_verdict`**: **GO**
- **Status**: Pronto para inclusão no congelamento experimental.
