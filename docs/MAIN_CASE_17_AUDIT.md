# Relatório de Auditoria Offline: main-case-17 (h11)

- **ID do Caso:** `main-case-17`
- **Pacote / Repositório:** `h11` (`https://github.com/python-hyper/h11`)
- **Vulnerabilidade:** `CVE-2025-43859` / `GHSA-vqfr-h8mv-ghfj`
- **Classificação CWE:** `CWE-444` (Inconsistent Interpretation of HTTP Requests - 'HTTP Request/Response Smuggling')
- **Licença do Projeto:** MIT (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `9462006f6ce4941661888228cbd4ac1ea80689b0` (tag `v0.15.0`)
- **Commit Corrigido (F):** `114803a29ce50116dc47951c690ad4892b1a36ed` (merge da correção, tag `v0.16.0`)
- **Relação Genealógica:** `V = F^1` (V é o primeiro pai do commit de merge F). O diff do merge `9462006...114803a` possui patch-id idêntico ao commit original do fork `dff7cc397a26ed4acdedd92d1bda6c8f18a6ed9f` (`7b83e7d5a5550d06569e024e8b73f0ade01ae078`).
- **Nuance Documental de Versão:** O texto do advisory menciona a versão 0.15.0, porém a auditoria genealógica comprova que a tag `v0.15.0` foi gerada no commit `9462006` antes da integração da correção no commit `114803a`, tornando `0.16.0` o primeiro release oficial efetivamente corrigido.

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-17/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-17/test_h11_chunked_footer_validation.py`
- **Mecanismo:** Envia chunk malformado cujo terminador é inválido (`"3\r\nxxx__1a\r\n"` onde `"__"` substitui `"\r\n"`).
  - Em V: `ChunkedReader` descarta 2 bytes cegamente sem checar se são `\r\n`, emitindo evento `Data` e permitindo descompasso de parser.
  - Em F: `ChunkedReader` valida a terminação e levanta `LocalProtocolError` / `RemoteProtocolError`.
- **Execuções sob 1 CPU / 1 GB / 128 PIDs:**
  - V Run 1: **FAIL (Exit 1)** em 0.34s (AssertionError: ProtocolError not raised)
  - V Run 2: **FAIL (Exit 1)** em 0.36s
  - F Run 1: **PASS (Exit 0)** em 0.32s
  - F Run 2: **PASS (Exit 0)** em 0.36s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider h11/tests/test_state.py h11/tests/test_headers.py h11/tests/test_events.py`
- **Resultado V:** PASS (16 passed em 0.58s)
- **Resultado F:** PASS (16 passed em 0.53s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `9462006f6ce4941661888228cbd4ac1ea80689b0`
- Commit F (`114803a29ce50116dc47951c690ad4892b1a36ed`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
