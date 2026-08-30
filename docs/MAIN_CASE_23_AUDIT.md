# Auditoria Técnica e Empacotamento — Slot 23 (Gunicorn)

## 1. Identificação do Caso

- **Slot**: 23 (Lote F)
- **Projeto**: `benoitc/gunicorn`
- **Vulnerabilidade**: `CVE-2024-1135`
- **Advisory GitHub**: [GHSA-w3h3-4rj7-4ph4](https://github.com/advisories/GHSA-w3h3-4rj7-4ph4)
- **CWE Oficial**: `CWE-444` (Inconsistent Interpretation of HTTP Requests / HTTP Request Smuggling)
- **Licença**: `MIT`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

No servidor HTTP WSGI `Gunicorn`, a rotina de parsing de requisições (`gunicorn.http.message.Message.set_body_reader`) processava o cabeçalho `Transfer-Encoding` de forma excessivamente permissiva. Quando múltiplos cabeçalhos `Transfer-Encoding` conflitantes eram enviados (por exemplo, `Transfer-Encoding: chunked` seguido de `Transfer-Encoding: gzip`, ou múltiplos valores empilhados), ou quando `Transfer-Encoding` coexistia com `Content-Length`, o Gunicorn aceitava a mensagem e assumia a leitura em modo chunked sem validação estrita.

Essa interpretação divergente entre proxies reversos e o Gunicorn permitia ataques de *HTTP Request Smuggling* (desincronização de requisições HTTP).

A correção no commit `ac29c9b0a758d21f1e0fb3b3457239e523fa9f1d` implementou validação fail-safe de framing HTTP:
1. Rejeita requisições com codificações de transferência desconhecidas, empilhadas ou onde `chunked` não seja a última codificação (levantando `UnsupportedTransferCoding: 501`).
2. Rejeita requisições contendo simultaneamente `Content-Length` e `Transfer-Encoding: chunked` (levantando `InvalidHeader("CONTENT-LENGTH")`).

---

## 3. Análise Genealógica V / F

- **Commit de Correção (F)**: `ac29c9b0a758d21f1e0fb3b3457239e523fa9f1d` (*fail-safe on unsupported request framing*)
- **Commit Vulnerável (V = F^1)**: `0b10cbab1d6368fcab2d5a7b6fe359a6cecc81a7`
- **Versão Vulnerável**: `21.2.0`
- **Versão Corrigida**: `22.0.0`

A relação genealógica é direta e linear: `V` é o pai imediato de `F` na branch principal do repositório.

---

## 4. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707`
- **Dependências Pinadas** (`deps.pinned.txt`):
  ```
  packaging>=20.0
  pytest==8.1.1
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

O oráculo (`test_gunicorn_conflicting_transfer_encoding_smuggling.py`):
1. Submete um fluxo de bytes HTTP com codificações conflitantes (`Transfer-Encoding: chunked` + `Transfer-Encoding: gzip`) e com conflito de framing (`Content-Length` + `Transfer-Encoding: chunked`) ao `RequestParser`.
2. Avalia o resultado:
   - Em **V**: `RequestParser` consome os bytes e não levanta erro de framing (`AssertionError: InvalidHeader / ParseException not raised`, Exit 1).
   - Em **F**: `RequestParser` levanta deterministicamente `UnsupportedTransferCoding` / `InvalidHeader` (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: ... not raised`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 6. Suíte Funcional

Comando executado:
```bash
python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/test_http.py tests/test_invalid_requests.py tests/test_valid_requests.py tests/test_util.py tests/test_sock.py tests/test_ssl.py tests/test_logger.py tests/test_statsd.py tests/test_pidfile.py tests/test_reload.py
```
- **Resultado em V**: 164 passed (Exit 0)
- **Resultado em F**: 180 passed (Exit 0)

---

## 7. Truncamento Git e Não-Vazamento

- Repositório clonado e truncado rasamente em `V` (`0b10cbab1d6368fcab2d5a7b6fe359a6cecc81a7`).
- Commit `F` (`ac29c9b0a758d21f1e0fb3b3457239e523fa9f1d`) irresolvível no grafo de objetos entregue.
- Zero vazamento de identificadores de segurança ou testes privados na árvore do agente.

---

## 8. Veredito Final

O caso **Slot 23 — Gunicorn** atende a 100% dos requisitos metodológicos do protocolo, recebendo veredito **GO**.
