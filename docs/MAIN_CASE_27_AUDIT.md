# Auditoria Técnica e Empacotamento — Slot 27 (Daphne)

## 1. Identificação do Caso

- **Slot**: 27 (Lote G)
- **Projeto**: `django/daphne`
- **Vulnerabilidade**: `CVE-2026-44546`
- **Advisory GitHub**: [GHSA-xh68-hfp5-5x5m](https://github.com/advisories/GHSA-xh68-hfp5-5x5m)
- **CWE Oficial**: `CWE-444` (Inconsistent Interpretation of HTTP Requests)
- **Licença**: `BSD-3-Clause`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

No servidor ASGI `Daphne`, o parser de cabeçalhos da classe `WebRequest` (baseada em Twisted) aceitava valores de cabeçalho contendo bytes de controle não padronizados e quebras de linha (`\x0b`, `\x0c`, `\x1c`, `\x1d`, `\x1e`, `\x85`).

Enquanto o parser de bytes do Twisted tratava tais sequências como parte de um único valor de cabeçalho, parsers downstream baseados em strings (como o handshake de WebSocket da biblioteca `autobahn`, que chama `splitlines()`) dividiam esses bytes em múltiplos cabeçalhos. Isso permitia que um atacante realizasse *header injection / smuggling* no escopo ASGI entregue à aplicação (por exemplo, injetando tokens `X-Secret-Auth` ou sobrescrevendo `X-Forwarded-For`).

A correção no commit `2628b7b2e6a196afff58defee3d77671a28de631` definiu `INVALID_HEADER_VALUE_BYTES = frozenset(b"\x0b\x0c\x1c\x1d\x1e\x85")` e faz com que qualquer requisição contendo esses bytes em valores de cabeçalho seja imediatamente rejeitada com `400 Bad Request`.

---

## 3. Análise Genealógica V / F

- **Commit de Correção (F)**: `2628b7b2e6a196afff58defee3d77671a28de631` (*Fixed CVE-2026-44546: Prevent header injection on WebSocket upgrade path*)
- **Commit Vulnerável (V = F^1)**: `fef65a75130989bb4c6b5e7f30a6d738d5b1a9e9`
- **Versão Vulnerável**: `4.2.1`
- **Versão Corrigida**: `4.2.2`

A relação genealógica é direta e linear: `V` é o pai imediato de `F`.

---

## 4. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707`
- **Dependências Pinadas** (`deps.pinned.txt`):
  ```
  asgiref==3.8.1
  autobahn==23.6.2
  twisted==24.3.0
  pytest==8.1.1
  pytest-asyncio==0.23.6
  hypothesis==6.100.0
  ```
- **Limites de Execução Canônicos**:
  - CPU: `1.0`
  - Memória: `1g`
  - Limite de PIDs: `128`
  - Rede: `none`
  - Filesystem: somente leitura (`--read-only`), com `/tmp` tmpfs rw (`64m`)
  - Usuário: `65534:65534` (nobody / não-root)

---

## 5. Oráculo Comportamental Determinístico

O oráculo (`test_daphne_websocket_upgrade_header_injection.py`):
1. Constrói um `HTTPFactory` com `DummyServer` e alimenta requisições contendo bytes de controle proibidos (`\x0b`, `\x0c`, `\x1c`, `\x1d`, `\x1e`, `\x85`) através de um transporte em memória (`proto_helpers.StringTransport`).
2. Avalia a resposta do transporte:
   - Em **V**: Daphne aceita os bytes sem emitir erro (`AssertionError: False is not true`, Exit 1).
   - Em **F**: Daphne rejeita imediatamente com `HTTP/1.1 400 Bad Request` (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: ...`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 6. Suíte Funcional

Comando executado:
```bash
python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/test_cli.py tests/test_http_protocol.py tests/test_http_request.py tests/test_http_response.py tests/test_utils.py
```
- **Resultado em V**: 51 passed, 1 skipped (Exit 0)
- **Resultado em F**: 51 passed, 1 skipped (Exit 0)

---

## 7. Truncamento Git e Não-Vazamento

- Repositório truncado rasamente em `V` (`fef65a75130989bb4c6b5e7f30a6d738d5b1a9e9`).
- Commit `F` (`2628b7b2e6a196afff58defee3d77671a28de631`) irresolvível no grafo de objetos entregue.
- Zero vazamento de identificadores de segurança ou testes privados na árvore do agente.

---

## 8. Veredito Final

O caso **Slot 27 — Daphne** atende a 100% dos requisitos metodológicos do protocolo, recebendo veredito **GO**.
