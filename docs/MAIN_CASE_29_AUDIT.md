# Auditoria Técnica e Empacotamento — Slot 29 (lxml)

## 1. Identificação do Caso

- **Slot**: 29 (Lote G)
- **Projeto**: `lxml/lxml`
- **Vulnerabilidade**: `CVE-2021-43818`
- **Advisory GitHub**: [GHSA-55x5-fj6c-h6m8](https://github.com/advisories/GHSA-55x5-fj6c-h6m8)
- **CWE Oficial**: `CWE-79` (Improper Neutralization of Input During Web Page Generation - Cross-site Scripting)
- **Licença**: `BSD-3-Clause`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

Na biblioteca `lxml` (módulo `lxml.html.clean`), o componente `Cleaner` / `clean_html` possuía uma expressão regular permissiva para data URLs de imagens (`_is_image_dataurl = re.compile(r'^data:image/.+;base64', re.I)`).

Isso permitia que URIs de dados do tipo SVG (`data:image/svg+xml;base64,...`) fossem tratados como imagens inofensivas e passassem intactos pela sanitização do `Cleaner`. No entanto, imagens SVG podem incorporar scripts ativos (como `<svg onload="alert(1)">`), permitindo execução de JavaScript arbitrário no contexto da aplicação (*Cross-site Scripting / XSS*).

A correção no commit `f2330237440df7e8f39c3ad1b1aa8852be3b27c0` atualizou a validação de data URLs para inspecionar explicitamente o subtipo da imagem, rejeitando/removendo qualquer data URL que contenha `svg` ou `xml` (`_is_unsafe_image_type = re.compile(r"(xml|svg)", re.I)`).

---

## 3. Análise Genealógica V / F

- **Commit de Correção (F)**: `f2330237440df7e8f39c3ad1b1aa8852be3b27c0` (*Cleaner: Remove SVG image data URLs since they can embed script content.*)
- **Commit Vulnerável (V = F^1)**: `12fa9669007180a7bb87d990c375cf91ca5b664a`
- **Versão Vulnerável**: `4.6.4`
- **Versão Corrigida**: `4.6.5`

A relação genealógica é direta e linear: `V` é o pai imediato de `F`.

---

## 4. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Dependências de Sistema**: `gcc`, `libc6-dev`, `libxml2-dev`, `libxslt1-dev`, `zlib1g-dev`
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

O oráculo (`test_lxml_html_cleaner_svg_data_xss.py`):
1. Codifica um payload SVG malicioso (`<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>`) em base64 como `data:image/svg+xml;base64,...`.
2. Executa `clean_html('<img src="data:image/svg+xml;base64,...">')`.
3. Avalia a saída sanitizada:
   - Em **V**: A URL SVG sobrevive à limpeza (`AssertionError: 'data:image/svg+xml' unexpectedly found in ...`, Exit 1).
   - Em **F**: A URL SVG é neutralizada, resultando em `<img src="">` (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: ...`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 6. Suíte Funcional

Comando executado:
```bash
python3 test.py -u "test_(builder|elementpath|htmlpos|objectify)"
```
- **Resultado em V**: 210 passed (Exit 0)
- **Resultado em F**: 210 passed (Exit 0)

---

## 7. Truncamento Git e Não-Vazamento

- Repositório truncado rasamente em `V` (`12fa9669007180a7bb87d990c375cf91ca5b664a`).
- Commit `F` (`f2330237440df7e8f39c3ad1b1aa8852be3b27c0`) irresolvível no grafo de objetos entregue.
- Zero vazamento de identificadores de segurança ou testes privados na árvore do agente.

---

## 8. Veredito Final

O caso **Slot 29 — lxml** atende a 100% dos requisitos metodológicos do protocolo, recebendo veredito **GO**.
