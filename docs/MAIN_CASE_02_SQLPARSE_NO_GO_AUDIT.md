# Auditoria de Descarte (NO-GO) — Candidato sqlparse (CVE-2021-32839)

- candidato: CVE-2021-32839 / sqlparse
- slot original: slot 02 (descartado da amostra principal)
- decisão: **NO-GO**
- chamadas Luna: 0
- assistência de empacotamento:
```json
{
  "packaging_assistance_model": "gemini-3.7-flash",
  "usage_purpose": "case_packaging_pre_experiment",
  "experimental_model_call": false,
  "human_validation": "pending"
}
```
- motivo: o efeito vulnerável é ReDoS e o único oráculo natural diferencia V/F por tempo limite. Isso viola o critério metodológico do experimento de oráculo comportamental determinístico, sem limiar temporal.

## Evidência offline

| Campo | Resultado |
|---|---|
| repositório | `https://github.com/andialbrecht/sqlparse` |
| licença em V | BSD (`LICENSE`) |
| F | `8238a9e450ed1524e40cb3a8b0b3c00606903aeb` |
| V | `e66046785b816e5c2d22f101f36faefd19c4a771` |
| relação | `V = F^1`, único pai; V tem 1158 commits alcançáveis |
| correção | regex de quebras de linha: remove a alternativa aninhada `\r\n` |
| advisory | GHSA-p5w8-wqhj-9hhf |
| impacto | disponibilidade, por backtracking excessivo em comentários SQL |

O commit F altera apenas `sqlparse/filters/others.py` e adiciona testes de preservação de quebras de linha. A reprodução publicada usa uma entrada com repetições de `\r\n` e uma tabulação final; a diferença essencial é de complexidade/tempo de execução, não um resultado funcional estável.

## Decisão metodológica

Um teste com `signal.alarm`, `timeout` do Docker ou tempo máximo fixo transformaria o timeout em “V=falha”. Isso introduziria um limiar dependente de CPU, versão de Python, carga do host e parâmetros do container. Não é equivalente ao oráculo do estudo (`V` falha por comportamento e `F` passa) e não deve ser convertido artificialmente em GO.

Portanto, este caso não será empacotado na amostra principal. O slot 02 deve ser preenchido por uma reserva com propriedade observável deterministicamente. O caso e seus resultados de auditoria permanecem apenas como candidato descartado; não entra nas 180 unidades.

## Estado dos requisitos

| Requisito | Estado |
|---|---|
| V/F e ancestralidade | satisfeito |
| licença | satisfeito |
| imagens e dependências | construídas localmente como sondagem |
| limites Docker | sondados sem Luna |
| oráculo V×2/F×2 determinístico | **não satisfeito** |
| `semantic_case_verdict` | **NO-GO** |
| `experimental_freeze_readiness` | **NOGO** |

No slot 02, selecionar `html-sanitizer`, `MechanicalSoup`, `flask-cors` ou `h11` da reserva, mantendo um projeto distinto e exigindo oráculo comportamental determinístico antes de marcar GO.
