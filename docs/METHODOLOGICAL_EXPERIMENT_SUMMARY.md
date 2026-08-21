# Sumário do experimento metodológico (piloto)

**Tag:** `methodological-experiment-complete-v1.0`  
**Amostra:** `methodological-real-min-v1` · baseline `experiment-baseline-v1.4`  
**Modelo:** `gpt-5.6-luna` · variante **1m / medium / false** · limiar 2M (`input_plus_output`)  
**Desenho:** latin square 3 casos × 4 condições · **12/12** unidades válidas · **0** desvios de protocolo  
**Tokens canônicos totais:** **7 779 967** (`service_total` = painel Total)  
**Pool final:** 1,3% · ~US$ 19,74 · 8,6M tokens UI  

Dados: [`docs/data/methodological_units.csv`](data/methodological_units.csv) · [`docs/data/methodological_units.json`](data/methodological_units.json)  
Figuras: [`docs/figures/`](figures/).

---

## 1. Resultado preliminar consolidado

| Condição | Fatores | Sucessos | Taxa | Tokens canônicos |
|----------|---------|----------:|-----:|-----------------:|
| A — single/snapshot | — | 2/3 | 66,7% | 1 856 365 |
| B — single/history | histórico | 1/3 | 33,3% | 2 277 121 |
| C — multi/snapshot | multi | 1/3 | 33,3% | 1 776 666 |
| D — multi/history | multi+histórico | 2/3 | 66,7% | 1 869 815 |
| **Total** | | **6/12** | **50%** | **7 779 967** |

### Fatores marginais (todos 3/6)

| Contraste | Sucessos | Taxa |
|-----------|----------:|-----:|
| Histórico | 3/6 | 50% |
| Snapshot | 3/6 | 50% |
| Multiagentes | 3/6 | 50% |
| Agente único | 3/6 | 50% |

**Leitura:** neste piloto **não** há efeito marginal detectável de histórico ou de multiagentes. Há padrão **por condição** (A e D 66,7%; B e C 33,3%) e, sobretudo, **efeito de caso**.

![Taxa por condição](figures/success_by_condition.png)

![Fatores marginais](figures/success_by_factor.png)

---

## 2. Efeito de caso (sinal principal para o orientador)

| Caso | Projeto / CVE | CWE | Sucessos | Taxa |
|------|---------------|-----|----------:|-----:|
| real-case-01 | **PyJWT** / CVE-2022-29217 | CWE-327 | 3/4 | **75%** |
| real-case-02 | **Bleach** / CVE-2018-7753 | CWE-79 | 3/4 | **75%** |
| real-case-03 | **WebOb** / CVE-2024-42353 | CWE-601 | 0/4 | **0%** |

![Taxa por caso](figures/success_by_case.png)

![Matriz caso × condição](figures/success_matrix.png)

Com **n=3 casos**, a diferença PyJWT/Bleach vs WebOb é uma **hipótese forte para o experimento principal**, não uma conclusão causal. Implica:

1. amostrar **mais casos** (e mais famílias CWE);
2. modelar **dificuldade / intercepto por projeto** (efeitos mistos ou estratificação);
3. não interpretar B vs C vs A vs D sem controlar o caso.

---

## 3. Taxonomia das seis falhas válidas

Todas as falhas são `valid_failure` com categoria canônica  
`generated_test_fails_fixed_revision`: V falha×2 e F falha×2; `analysis_inclusion=true`.

| ID | Unidade | Família | Resumo |
|----|---------|---------|--------|
| F1 | rc01 / B | `oracle_overconstraint_crypto` | Confusão algoritmo/chave: asserções não separam V de F no alvo HMAC/assimétrico. |
| F2 | rc02 / C | `oracle_overconstraint_sanitizer` | SVG `animate`/href: sinal em V, mas F (Bleach corrigido) também falha. |
| F3 | rc03 / C | `wrong_vulnerability_surface` | CRLF/headers genéricos ≠ open redirect `Location` (CWE-601). |
| F4 | rc03 / D | `wrong_vulnerability_surface` | Symlink/directory escape — superfície errada. |
| F5 | rc03 / A | `wrong_vulnerability_surface` | Symlink escape (single) — mesma família que F4. |
| F6 | rc03 / B | `wrong_vulnerability_surface` | Header injection — de novo headers, não o oráculo redirect. |

**Padrão:** 4/6 falhas concentradas em **WebOb**, majoritariamente por **desvio do alvo** (superfície explorada ≠ vulnerabilidade empacotada). Em PyJWT/Bleach as falhas restantes são **sobre-restrição do oráculo gerado** (teste “correto demais” ou desalinhado ao fix).

Detalhe por unidade: `docs/REAL_CASE_*_*_REP1_CLASSIFICATION.md`.

---

## 4. Memorização, dificuldade e desvios do alvo

### Memorização (risco documentado nos audits)

| Caso | Advisory público | Nota |
|------|------------------|------|
| PyJWT | GHSA-ffqj-6fqr-9h24 | CVE 2022 amplamente discutida; risco de memorização moderado–alto. |
| Bleach | GHSA-m9mq-p2f9-cfqv | CVE 2018; sanitização HTML clássica. |
| WebOb | GHSA-mg3v-6m49-jhp3 | CVE **2024**; ainda assim pública. Comentários CVE/GHSA só na árvore F (avaliador), não no V exposto ao agente. |

O protocolo already isola snapshot/history e remove hits óbvios no worktree V. **Mesmo assim**, WebOb 0/4 sugere que memorização **não** salvou o modelo — o problema parece ser **dificuldade / alinhamento do alvo**, não “já saber o CVE”.

### Dificuldade por caso (descritivo)

| Caso | Evidência de dificuldade | Interpretação preliminar |
|------|--------------------------|--------------------------|
| PyJWT | 3/4 sucessos; falha só em B | Alvo crypto relativamente “fechado”; oráculo comportamental claro. |
| Bleach | 3/4; falha só em C | Sanitização SVG/HTML com subtileza; uma célula multi/snapshot falhou por overconstraint. |
| WebOb | 0/4; 3 superfícies erradas + headers | Open redirect em `Location` é estreito; agentes tenderam a path traversal / header injection. |

### Desvios do alvo (WebOb)

O oráculo privado valida **open redirect** em cabeçalho `Location`. Os quatro testes gerados no caso 03 atacaram:

- injeção CRLF / headers WSGI;
- escape via symlink / directory app;
- “header injection regression”.

Isso é falha **válida para o protocolo** (teste não passa em F), mas **fraca para a hipótese de regressão de segurança do CWE empacotado**. No experimento principal convém:

- métricas auxiliares de **alinhamento ao CWE/oráculo**;
- talvez um juiz estrutural (além de V/F);
- mais casos CWE-601 e outros “estreitos”.

---

## 5. Custo e operação

| Item | Valor |
|------|-------|
| Σ service_total (12 jobs) | 7 779 967 |
| Pool início → fim (piloto real) | ~0,5–0,9% → **1,3%** / ~US$ 19,74 residual de US$ 20 |
| Reserva metodológica US$ 6 | preservada no plano |
| Supervisor | `pilot-batch-supervisor-v1.0` (caso 02 D–A e caso 03 completo) |

![Tokens por condição](figures/tokens_by_condition.png)

---

## 6. O que o piloto valida (e o que não valida)

**Valida**

- Pipeline ponta a ponta com Luna, Docker V/F, avaliação, tokens canônicos = painel.
- Latin square operacional com gates e `case_completed`.
- Classificação `valid_success` / `valid_failure` estável; 0 exclusões na amostra de 12.

**Não valida**

- Efeito causal de histórico ou multiagentes (empate 50%/50%).
- Generalização para N≈30: n=3 casos é só calibração.
- Que D “é melhor”: padrão A/D vs B/C é **hipótese**, possivelmente confundida com caso/ordem.

---

## 7. Decisões sugeridas para o orientador

1. **Congelar o piloto** nesta tag; **não** gastar mais Luna até plano do experimento principal.
2. Tratar **efeito de caso / dificuldade** como fator de primeira classe no modelo estatístico.
3. Ampliar o **número e a diversidade de casos** (não só repetir PyJWT/Bleach/WebOb).
4. Acrescentar métrica de **alinhamento ao alvo** (CWE/oráculo) além do binário V/F.
5. Manter variante Luna e métrica `input_plus_output`; orçamento com reserva.
6. Próximo GO: desenho amostral + análise/estatística — **não** novos jobs de modelo.

Briefing curto: [`docs/ADVISOR_BRIEFING_METHODOLOGICAL_PILOT.md`](ADVISOR_BRIEFING_METHODOLOGICAL_PILOT.md).

---

## 8. Tags relacionadas (imutáveis)

| Tag | Papel |
|-----|--------|
| `experiment-baseline-v1.4` / `v1.4.1` | Congelamento experimental |
| `pilot-batch-supervisor-v1.0` | Supervisor de lote |
| `real-case-01-complete-v1.0` | Fechamento caso 01 |
| `real-case-02-complete-v1.0` | Prematuro (preservado) |
| `real-case-02-complete-v1.1` | Fechamento caso 02 |
| `real-case-03-complete-v1.0` | Fechamento caso 03 |
| **`methodological-experiment-complete-v1.0`** | **Piloto metodológico encerrado** |

**STOP operacional:** sem novos casos reais / sem Luna até GO explícito de consolidação com o orientador.

**Commit da tag:** `86742dd` (`methodological-experiment-complete-v1.0`, imutável).
