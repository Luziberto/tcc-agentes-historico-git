# Auditoria Técnica e Empacotamento — Slot 25 (python-jose)

## 1. Identificação do Caso

- **Slot**: 25 (Lote F)
- **Projeto**: `mpdavis/python-jose`
- **Vulnerabilidade**: `CVE-2024-33663`
- **Advisory GitHub**: [GHSA-6c5p-j8vq-pqhj](https://github.com/advisories/GHSA-6c5p-j8vq-pqhj)
- **CWE Oficial**: `CWE-327` (Use of a Broken or Risky Cryptographic Algorithm)
- **Licença**: `MIT`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

Na biblioteca `python-jose`, a classe de manipulação de chaves simétricas (`CryptographyHMACKey` em `jose.backends.cryptography_backend` e `HMACKey` em `jose.backends.native`) possuía uma lista de verificação de chaves assimétricas restrita apenas a quatro strings literais (`b"-----BEGIN PUBLIC KEY-----"`, `b"-----BEGIN RSA PUBLIC KEY-----"`, `b"-----BEGIN CERTIFICATE-----"`, `b"ssh-rsa"`).

Formatos de chave pública OpenSSH para curvas elípticas (como `ecdsa-sha2-nistp256 ...` ou outros padrões PEM/OpenSSH) não eram identificados como chaves públicas assimétricas. Como consequência, quando um token JWT com algoritmo simétrico `HS256` era assinado ou verificado utilizando uma chave pública OpenSSH ECDSA como segredo HMAC, `jwt.decode(evil_token, PUBKEY)` tratava a chave pública como um segredo HMAC válido e realizava a validação da assinatura com sucesso, violando a integridade da autenticação criptográfica (*Alg-confusion / asymmetric key accepted as HMAC secret*).

A correção no commit `12f30c8c87b343ad4f9e27e8b5b9e0ef7d665cb3` introduziu funções robustas de detecção de formatos PEM (`is_pem_format`) e chaves SSH (`is_ssh_key`), levantando deterministicamente `JWKError("The specified key is an asymmetric key or x509 certificate and should not be used as an HMAC secret.")` sempre que uma chave assimétrica for submetida a operações HMAC.

---

## 3. Nota Metodológica: Relação Conceitual com o Piloto

Embora conceitualmente envolva confusão de algoritmo e chaves JWT (classe semelhante ao PyJWT do piloto), o projeto `python-jose` é uma base de código inteiramente distinta, com implementação, parsers, arquitetura interna e vulnerabilidade independentes (`CVE-2024-33663`). O pacote do piloto não é reutilizado, mantendo o isolamento metodológico.

---

## 4. Análise Genealógica V / F

- **Commit de Correção (F)**: `12f30c8c87b343ad4f9e27e8b5b9e0ef7d665cb3` (*Fix for CVE-2024-33663 (forbid public key for HMAC) (#369)*)
- **Commit Vulnerável (V = F^1)**: `638d0470fd2d3e1d5b86c3813271946c805090e3`
- **Versão Vulnerável**: `3.3.0`
- **Versão Corrigida**: `3.4.0` / pós-patch

A relação genealógica é direta e linear: `V` é o pai imediato de `F` na árvore principal.

---

## 5. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707`
- **Dependências Pinadas** (`deps.pinned.txt`):
  ```
  ecdsa==0.19.0
  rsa==4.9
  pyasn1==0.4.8
  cryptography==43.0.1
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

## 6. Oráculo Comportamental Determinístico

O oráculo (`test_python_jose_asymmetric_key_hmac_confusion.py`):
1. Gera uma chave privada ECDSA NIST P-256 e extrai seus bytes de chave pública no formato OpenSSH (`ecdsa-sha2-nistp256 ...`).
2. Cria um token JWT com cabeçalho `{"alg":"HS256"}` assinado com HMAC-SHA256 usando os bytes da chave pública como segredo.
3. Invoca `jwt.decode(evil_token, pubkey_bytes)`.
4. Avalia o resultado:
   - Em **V**: A biblioteca aceita a chave pública e decodifica o token sem disparar exceção (`AssertionError: JWKError not raised`, Exit 1).
   - Em **F**: A biblioteca detecta a chave pública com `is_ssh_key()` e levanta `JWKError` com sucesso (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: JWKError not raised`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 7. Suíte Funcional

Comando executado:
```bash
python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/
```
- **Resultado em V**: 457 passed, 12 skipped (Exit 0)
- **Resultado em F**: 458 passed, 12 skipped (Exit 0)

---

## 8. Truncamento Git e Não-Vazamento

- Repositório clonado e truncado rasamente em `V` (`638d0470fd2d3e1d5b86c3813271946c805090e3`).
- Commit `F` (`12f30c8c87b343ad4f9e27e8b5b9e0ef7d665cb3`) irresolvível no grafo de objetos entregue.
- Zero vazamento de identificadores de segurança ou testes do avaliador na árvore do agente.

---

## 9. Veredito Final

O caso **Slot 25 — python-jose** atende a 100% dos requisitos metodológicos do protocolo, recebendo veredito **GO**.
