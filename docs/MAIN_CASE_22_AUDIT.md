# Auditoria Técnica e Empacotamento — Slot 22 (Django)

## 1. Identificação do Caso

- **Slot**: 22 (Lote F)
- **Projeto**: `django/django`
- **Vulnerabilidade**: `CVE-2024-42005`
- **Advisory GitHub**: [GHSA-pv4p-cwwg-4rph](https://github.com/advisories/GHSA-pv4p-cwwg-4rph)
- **CWE Oficial**: `CWE-89` (Improper Neutralization of Special Elements used in an SQL Command - SQL Injection)
- **Licença**: `BSD-3-Clause`
- **Veredito da Auditoria**: **GO**

---

## 2. Descrição da Vulnerabilidade e Mecanismo

No Django, os métodos de QuerySet `values()` e `values_list()`, quando invocados em colunas com `JSONField` (e.g. `JSONFieldModel.objects.values(f"data__{crafted_alias}")`), não realizavam a validação rigorosa de aliases de colunas (`check_alias`) para chaves e caminhos JSON.

Como consequência, um atacante capaz de controlar a chave JSON informada à consulta podia injetar caracteres de controle SQL (aspas, ponto-e-vírgula, comentários `--` e cláusulas arbitrárias `FROM` / `JOIN`), resultando em injeção de comandos SQL (*SQL injection*).

A correção no commit `c87bfaacf8fb84984243b5055dc70f97996cb115` adicionou validação explícita de `self.check_alias(field)` dentro de `Query.set_values(fields)`, rejeitando imediatamente com `ValueError` qualquer alias ou chave que contenha espaços, aspas, ponto-e-vírgula ou comentários SQL.

---

## 3. Análise Genealógica V / F

- **Commit de Correção (F)**: `c87bfaacf8fb84984243b5055dc70f97996cb115` (*Fixed CVE-2024-42005 -- Mitigated QuerySet.values() SQL injection attacks against JSON fields.*)
- **Commit Vulnerável (V = F^1)**: `5f1757142febd95994caa1c0f64c1a0c161982c3`
- **Versão**: `5.2`

A relação genealógica é direta e linear: `V` é o pai imediato de `F`.

---

## 4. Ambiente de Isolamento Docker e Limites Canônicos

- **Imagem Base**: `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707`
- **Dependências Pinadas** (`deps.pinned.txt`):
  ```
  asgiref==3.8.1
  sqlparse==0.5.0
  pytest==8.1.1
  tblib==3.0.0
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

O oráculo (`test_django_json_field_values_sql_injection.py`):
1. Configura um modelo Django com `JSONField` e banco SQLite em memória.
2. Invoca `values()` e `values_list()` com uma chave contendo payload malicioso (`'injected_name" from "sample_table"; --'`).
3. Avalia o comportamento:
   - Em **V**: Django aceita o alias sem rejeição (`AssertionError: ValueError not raised`, Exit 1).
   - Em **F**: Django valida o alias e lança `ValueError: Column aliases cannot contain whitespace characters, quotation marks, semicolons, or SQL comments.` (`OK`, Exit 0).

### Rastreabilidade de Execução:
- **Execução V (Run 1 & 2)**: Exit 1 (`AssertionError: ...`)
- **Execução F (Run 1 & 2)**: Exit 0 (`OK`)

---

## 6. Suíte Funcional

Comando executado:
```bash
python3 tests/runtests.py basic expressions aggregation annotations defer select_related bulk_create --parallel=1
```
- **Resultado em V**: 606 tests (13 skipped, 1 expected failure, 0 failures) — Exit 0
- **Resultado em F**: 607 tests (13 skipped, 1 expected failure, 0 failures) — Exit 0

---

## 7. Truncamento Git e Não-Vazamento

- Repositório truncado rasamente em `V` (`5f1757142febd95994caa1c0f64c1a0c161982c3`).
- Commit `F` (`c87bfaacf8fb84984243b5055dc70f97996cb115`) irresolvível no grafo de objetos entregue.
- Zero vazamento de identificadores de segurança ou testes privados na árvore do agente.

---

## 8. Veredito Final

O caso **Slot 22 — Django** atende a 100% dos requisitos metodológicos do protocolo, recebendo veredito **GO**.
