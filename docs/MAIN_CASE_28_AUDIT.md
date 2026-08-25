# Auditoria Técnica e Empacotamento — Slot 28 (PyYAML)

## 1. Identificação do Caso

- **Slot**: 28 (Lote G)
- **Projeto**: `yaml/pyyaml`
- **Vulnerabilidade**: `CVE-2020-14343`
- **Advisory GitHub**: [GHSA-8q59-q68h-6hv4](https://github.com/advisories/GHSA-8q59-q68h-6hv4)
- **CWE Oficial**: `CWE-20` (Improper Input Validation) / `CWE-502` (Deserialization of Untrusted Data)
- **Licença**: `MIT`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

Na biblioteca `PyYAML`, o carregador padrão recomendado para YAML confiável (`FullLoader` / `yaml.full_load`) registrava diversos construtores perigosos herdados de tags Python (`tag:yaml.org,2002:python/object/new:`, `tag:yaml.org,2002:python/object:`, `tag:yaml.org,2002:python/module:`).

Isso permitia que um atacante fornecesse payloads YAML não confiáveis capazes de instanciar classes Python arbitrárias com estado e importar módulos via `yaml.full_load()`.

A correção no commit `a001f2782501ad2d24986959f0239a354675f9dc` removeu esses construtores do `FullConstructor`, movendo-os exclusivamente para o `UnsafeConstructor` (utilizado apenas por `yaml.unsafe_load`). No `FullLoader`, o processamento de qualquer tag `python/object`, `python/object/new` ou `python/module` levanta deterministicamente `yaml.constructor.ConstructorError: could not determine a constructor for the tag ...`.

---

## 3. Análise Genealógica V / F

- **Commit de Correção (F)**: `a001f2782501ad2d24986959f0239a354675f9dc` (*Fix for CVE-2020-14343*)
- **Commit Vulnerável (V = F^1)**: `fe150624146ee631bb0f95e45731e8b01281fed6`
- **Versão Vulnerável**: `5.3.1`
- **Versão Corrigida**: `5.4`

A relação genealógica é direta e linear: `V` é o pai imediato de `F` na branch principal do Git.

---

## 4. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Dependências Pinadas** (`deps.pinned.txt`):
  ```
  setuptools<60
  cython<3.0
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

O oráculo (`test_pyyaml_arbitrary_object_construction_fullloader.py`):
1. Submete payloads YAML com tags `!!python/object/new:tuple [ [1, 2, 3] ]` e `!!python/module:math` para `yaml.full_load()`.
2. Avalia o resultado:
   - Em **V**: `FullLoader` instancia o objeto e importa o módulo sem disparar exceção (`AssertionError: ConstructorError not raised`, Exit 1).
   - Em **F**: `FullLoader` rejeita as tags e levanta `ConstructorError` com sucesso (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: ConstructorError not raised`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 6. Suíte Funcional

Comando executado:
```bash
python3 tests/lib3/test_all.py
```
- **Resultado em V**: 2614 testes executados e aprovados (Exit 0)
- **Resultado em F**: 2614 testes executados e aprovados (Exit 0)

---

## 7. Truncamento Git e Não-Vazamento

- Repositório truncado rasamente em `V` (`fe150624146ee631bb0f95e45731e8b01281fed6`).
- Commit `F` (`a001f2782501ad2d24986959f0239a354675f9dc`) completamente irresolvível no grafo de objetos.
- Zero vazamento de identificadores de segurança ou testes do avaliador na árvore do agente.

---

## 8. Veredito Final

O caso **Slot 28 — PyYAML** atende a 100% dos requisitos metodológicos do protocolo, recebendo veredito **GO**.
