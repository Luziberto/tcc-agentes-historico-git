# Auditoria Técnica e Empacotamento — Slot 30 (Uvicorn)

## 1. Identificação do Caso

- **Slot**: 30 (Lote G)
- **Projeto**: `encode/uvicorn`
- **Vulnerabilidade**: `CVE-2020-7695`
- **Advisory GitHub**: [GHSA-f97h-2pfx-f59f](https://github.com/advisories/GHSA-f97h-2pfx-f59f)
- **CWE Oficial**: `CWE-74` (Improper Neutralization of Special Elements in Output Used by a Downstream Component) / `CWE-113` (Improper Neutralization of CRLF Sequences in HTTP Headers - 'HTTP Request/Response Splitting')
- **Família de Vulnerabilidade (`vulnerability_family`)**: `response_header_crlf`
- **Licença**: `BSD-3-Clause`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

No `uvicorn` (especificamente na implementação de protocolo `uvicorn.protocols.http.httptools_impl.HttpToolsProtocol`), valores de cabeçalhos de resposta HTTP fornecidos por aplicações ASGI eram serializados diretamente no stream de bytes da conexão TCP (`self.transport.write(...)`) sem validação contra caracteres de quebra de linha (`\r`, `\n`) ou bytes de controle ASCII (`[\x00-\x1F\x7F]`).

Quando uma aplicação ASGI enviava cabeçalhos de resposta contendo sequências `\r\n` (ex: `(b"set-cookie", b"session=abc\r\nInjected-Header: pwned")`), a camada de protocolo formatava os bytes crus diretamente na resposta HTTP sem escape nem sanitização, permitindo injeção arbitrária de cabeçalhos e divisão de resposta HTTP (*HTTP Response Splitting*).

A correção em `0.11.7` (`789e2f135f361d26adda67918fe3f7c4b6ec01b8`) introduziu validação estrita de nomes (`HEADER_RE`) e valores (`HEADER_VALUE_RE`) com expressões regulares no `httptools_impl.py`, levantando deterministicamente `RuntimeError("Invalid HTTP header value.")` caso caracteres de controle ou CRLF estejam presentes. O ciclo de resposta ASGI captura a exceção e impede a emissão de qualquer cabeçalho corrompido na conexão.

---

## 3. Nota Metodológica: Família de Vulnerabilidade (`vulnerability_family: response_header_crlf`)

Tanto o Slot 18 (`bottle`) quanto o Slot 30 (`uvicorn`) tratam de injeção de cabeçalhos via CRLF (`response_header_crlf`). Ambos os projetos são completamente independentes em arquitetura (WSGI tradicional no Bottle vs. servidor ASGI com `httptools` no Uvicorn) e base de código. 

A inclusão de ambos na amostra principal de 30 casos é metodologicamente válida, mas é formalmente rotulada sob a família `response_header_crlf` para:
1. Controlar a repetição da classe de falha na análise estatística de resultados;
2. Impedir que ambos sejam selecionados simultaneamente na subamostra estratificada de 5 casos do modelo Sol.

---

## 4. Análise Genealógica V / F

- **Commit de Correção (F)**: `789e2f135f361d26adda67918fe3f7c4b6ec01b8` (*Disallow invalid header characters (#725)*)
- **Commit Vulnerável (V = F^1)**: `81f213619d05dd9eb4648271dc1df2cd8b6462d7` (*Brings back windows testing to CI (#685)*)
- **Versão Vulnerável**: `0.11.6` (baseada na tag `0.11.6` em `f6239169`)
- **Versão Corrigida**: `0.11.7` (incorporada na tag `0.11.7` em `178bee6`)

A relação genealógica é direta e linear: `V` é o pai imediato de `F` no histórico principal do Git.

---

## 5. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Dependências Pinadas** (`deps.pinned.txt`):
  ```
  click==7.1.2
  h11==0.9.0
  websockets==8.1
  httptools==0.1.1
  pytest==8.1.1
  requests==2.31.0
  ```
- **Limites de Execução Canônicos**:
  - CPU: `1.0`
  - Memória: `1g`
  - Limite de PIDs: `128`
  - Rede: `none`
  - Filesystem: somente leitura (`--read-only`), com `/tmp` tmpfs rw (`64m`)
  - Usuário: `65534:65534` (nobody / não-root)

---

## 6. Oráculo Comportamental Determinístico

O oráculo (`test_uvicorn_crlf_header_injection.py`) implementa um teste comportamental completo do protocolo ASGI em memória:
1. Instancia `HttpToolsProtocol` conectado a um `MockTransport` e `MockLoop` (sem sockets de rede reais nem concorrência externa).
2. Fornece uma aplicação ASGI que emite um cabeçalho HTTP com CRLF embutido (`(b"set-cookie", b"session=abc123\r\nInjected-Header: pwned")`).
3. Envia uma requisição HTTP válida `GET / HTTP/1.1\r\nHost: example.org\r\n\r\n` e executa um ciclo de eventos do loop.
4. Inspeciona os bytes brutos emitidos no buffer do `MockTransport`:
   - Em **V**: Os bytes crus contêm `b"Injected-Header: pwned"` como linha de cabeçalho na resposta HTTP wire (`AssertionError`, Exit 1).
   - Em **F**: A biblioteca rejeita o valor inválido com `RuntimeError("Invalid HTTP header value.")`, o ciclo de resposta intercepta o erro e nenhum cabeçalho injetado é emitido no buffer wire (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: b'Injected-Header: pwned' unexpectedly found`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 7. Suíte Funcional

Comando executado:
```bash
python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider -k "not test_supported_upgrade_request" tests/protocols/test_http.py tests/protocols/test_utils.py tests/test_config.py tests/test_default_headers.py
```
- **Resultado em V**: 97 passed, 2 deselected (Exit 0)
- **Resultado em F**: 97 passed, 2 deselected (Exit 0)

---

## 8. Truncamento Git e Não-Vazamento

- O repositório exposto ao agente foi clonado com histórico raso truncado em `V` (`81f213619d05dd9eb4648271dc1df2cd8b6462d7`).
- O commit `F` (`789e2f135f361d26adda67918fe3f7c4b6ec01b8`) é completamente irresolvível no repositório de trabalho.
- Nenhuma menção a `CVE-2020-7695`, `GHSA-f97h-2pfx-f59f` ou hashes privados existe na árvore visível ao agente.

---

## 9. Veredito Final

O caso **Slot 30 — Uvicorn** atende a 100% dos requisitos metodológicos e técnicos do protocolo, recebendo veredito **GO**.
