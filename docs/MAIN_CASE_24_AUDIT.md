# Auditoria Técnica e Empacotamento — Slot 24 (Paramiko)

## 1. Identificação do Caso

- **Slot**: 24 (Lote F)
- **Projeto**: `paramiko/paramiko`
- **Vulnerabilidade**: `CVE-2023-48795` (Terrapin Attack)
- **Advisory GitHub**: [GHSA-45x7-px36-x8w8](https://github.com/advisories/GHSA-45x7-px36-x8w8)
- **CWE Oficial**: `CWE-345` (Insufficient Verification of Data Authenticity) / `CWE-354` (Improper Validation of Integrity Check Value)
- **Licença**: `LGPL-2.1-or-later`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

Na implementação do protocolo SSH em `Paramiko`, um atacante em posição de *man-in-the-middle* (MitM) podia manipular números de sequência de pacotes TCP durante a negociação inicial de chaves (*key exchange* / KEX) sem que o HMAC da mensagem autenticasse o handshake antes de `NEWKEYS` (*Terrapin Attack* - `CVE-2023-48795`).

Isso permitia truncar ou injetar mensagens de extensão (como `EXT_INFO`), desativando recursos de segurança ou forçando clientes a utilizar algoritmos de autenticação mais fracos.

A correção introduziu a extensão OpenSSH de *strict key exchange* (`kex-strict-c-v00@openssh.com` no cliente e `kex-strict-s-v00@openssh.com` no servidor). Quando ambas as partes concordam com o modo estrito, os números de sequência são estritamente resetados para zero em `NEWKEYS` e qualquer mensagem inesperada ou fora de ordem durante o handshake provoca terminação imediata da conexão com `MessageOrderError`.

---

## 3. Análise Genealógica V / F

- **Commit de Correção (F)**: `f0881ba8af57d1a122ef19c40d144afdcb6e0824` (*Release 3.4.0 com mitigação completa para Terrapin CVE-2023-48795*)
- **Commit Vulnerável (V)**: `8e389c77660c5cdae3069b478665427d23012853` (*Release 3.3.1*)
- **Versão Vulnerável**: `3.3.1`
- **Versão Corrigida**: `3.4.0`

---

## 4. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707`
- **Dependências Pinadas** (`deps.pinned.txt`):
  ```
  bcrypt==4.1.2
  cryptography==42.0.5
  pynacl==1.5.0
  pytest==8.1.1
  invoke==2.2.0
  pytest-relaxed==2.0.2
  decorator==5.1.1
  six==1.16.0
  icecream==2.1.3
  asttokens==2.4.1
  executing==2.0.1
  pygments==2.17.2
  colorama==0.4.6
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

O oráculo (`test_paramiko_terrapin_strict_kex_negotiation.py`):
1. Cria pares de sockets locais em memória (`socket.socketpair()`).
2. Dispara `_send_kex_init()` em modo cliente e servidor.
3. Avalia o conteúdo binário dos pacotes e a presença de `MessageOrderError`:
   - Em **V**: Os pacotes KEXINIT não anunciam `kex-strict-c-v00@openssh.com` / `kex-strict-s-v00@openssh.com` e `MessageOrderError` não existe (`AssertionError: ... not found in ...`, Exit 1).
   - Em **F**: Os pacotes KEXINIT anunciam estritamente as extensões e `MessageOrderError` é instanciado (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: ...`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 6. Suíte Funcional

Comando executado:
```bash
python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/test_message.py tests/test_buffered_pipe.py tests/test_packetizer.py tests/test_kex.py
```
- **Resultado em V**: 30 passed (Exit 0)
- **Resultado em F**: 30 passed (Exit 0)

---

## 7. Truncamento Git e Não-Vazamento

- Repositório truncado rasamente em `V` (`8e389c77660c5cdae3069b478665427d23012853`).
- Commit `F` (`f0881ba8af57d1a122ef19c40d144afdcb6e0824`) irresolvível no grafo de objetos entregue.
- Zero vazamento de identificadores de segurança ou testes privados na árvore do agente.

---

## 8. Veredito Final

O caso **Slot 24 — Paramiko** atende a 100% dos requisitos metodológicos do protocolo, recebendo veredito **GO**.
