# Emenda Sol — protocolo de extensão (pré-execução)

**Status da coleta (2026-09-21):** Sol original e Extensão 1 executados. Extensão 2 **não** executada. Decisão de análise em [`SOL_DISPOSITION.md`](SOL_DISPOSITION.md). O restante deste arquivo é o registro pré-execução e não foi reescrito depois dos resultados.

**Status original:** emenda pré-registrada · **HOLD** de execução Sol até a tag `sol-extension-amendment-v1.0`.  
**Parent baseline:** `main-experiment-baseline-v1.0` @ `ca441ef4c8f11e2367b26eef70f72509c098e75a`  
**Config:** `config/sol_extension_v1.0.json`  
**Não altera:** freeze/fila das **780** unidades, digest SHA da queue, nem a tag baseline.

## Motivo (registrado antes de qualquer Sol)

Sobra de cota no painel após Luna+Terra, **sem** observar resultados Sol. Ampliar Sol de 5 para até 15 casos (120 jobs exploratórios) aumenta diversidade de estratos CWE. Seleção dos 10 adicionais usa **somente** metadados do freeze (`expected_cwe_private` / exclusões), **nunca** resultados Luna/Terra.

## Contagem

| Bloco | Casos | Jobs | Cohort |
|-------|------:|-----:|--------|
| Sol original (fila 780) | 5 | 60 | `original` |
| Extensão 1 | 5 | 60 | `extension` |
| Extensão 2 (execução condicional) | 5 | 60 | `extension` |
| **Sol se Ext2 rodar** | **15** | **180** | — |
| **Total experimento** | — | **900** | 780 confirmatórias + 120 exploratórias |

Extensão 1 e Extensão 2 estão **pré-registradas** nesta emenda. Só a **execução** da Extensão 2 depende da regra de cota.

Sol original (freeze): `main-case-01`, `22`, `23`, `25`, `28`.

## Checkpoints (somente entre blocos completos)

Não interromper um bloco no meio por atingir 80–85%. Ordem:

1. Sol original — 60 jobs (resume da fila congelada).
2. Checkpoint de cota (painel).
3. Extensão 1 — 60 jobs.
4. Checkpoint de cota (painel).
5. Extensão 2 — 60 jobs **somente se** a regra de cota permitir.

Decisão de avançar: **apenas consumo/cota**, nunca sucesso/falha científica do modelo.

### Regra de cota reproduzível

Executar o próximo bloco somente se:

```text
uso_atual_pct + 1,10 × consumo_pct_do_bloco_Sol_anterior <= 85
```

- Após Sol original → “bloco anterior” = Sol original (libera Ext1).
- Após Ext1 → “bloco anterior” = Ext1 (libera Ext2).
- Não mirar 100% da cota (Sol tem preço maior e surtaxa quando a entrada ultrapassa ~272k tokens na documentação Cursor). Margem prudente ~15–20% residual.

### Hard cap canônico (harness)

O teto **780 000 000** tokens canônicos (`input+output` / `service_total`) permanece **compartilhado** entre as 780 originais e a extensão. Jobs da extensão gravam sob `results/main/` e entram em `accumulated_canonical_tokens`. O supervisor deve parar antes do próximo job se `used >= cap`.

## Cohort e rastreabilidade

**Não** reescrever `record.json` Luna/Terra já concluídos.

Classificação no agregador:

| Critério | `cohort` |
|----------|----------|
| `unit_id` ∈ fila congelada 780 | `original` |
| `unit_id` ∈ `sol_extension_v1.0.json` (Ext1∪Ext2) | `extension` |

Records Sol **novos** podem gravar `cohort` na criação. CSV/JSON derivados podem expor a coluna para todas as unidades.

## Seleção dos 10 casos (determinística)

`primary_cwe` := `expected_cwe_private` no freeze. Casos com múltiplos CWEs no texto usam **só** esse campo (ex.: `main-case-28` → `CWE-20`).

1. Coberto inicial = `primary_cwe` dos 5 Sol originais → `{CWE-20, CWE-295, CWE-327, CWE-444, CWE-89}`.
2. Elegíveis = 30 casos − originais − `{main-case-18, main-case-30}` (exclusão CRLF do freeze).
3. Percorrer elegíveis em ordem crescente de `case_id`.
4. Selecionar se `primary_cwe` ainda não coberto; marcar coberto.
5. Parar em **10** casos.

Lista congelada (teste unitário):

| Ordem | Caso | primary_cwe | Bloco |
|------:|------|-------------|-------|
| 1–5 | 02, 04, 06, 07, 09 | 79, 345, 200, 913, 367 | Ext1 |
| 6–10 | 10, 12, 13, 14, 15 | 772, 770, 78, 346, 696 | Ext2 |

Protocolo de execução dos extras: mesmas condições A–D, 3 repetições, latin square por índice de caso, pin Sol idêntico ao freeze (`gpt-5.6-sol` / `1m` / `medium` / `fast=false`).

## Sol original vs extensão (harness)

- **Sol original:** resume da fila 780 (`skip_completed`), segmento Sol após Luna+Terra. Preferir o mesmo contrato da baseline (IDs, prompts, hashes, params, ordem). Flag operacional `--continue-sol-only` só seleciona esse segmento; testes devem provar equivalência aos 60 IDs da queue.
- **Extensão:** runner da emenda (`sol-extension-plan` / `sol-extension-run`); **não** altera o digest das 780.

## Análises a apresentar

1. **Original:** 780 execuções (baseline).
2. **Ampliada:** até 900 (780 + extensão executada).
3. **Sensibilidade:** repetir conclusões só com as 780 originais.

Não apresentar 900 como se estivessem previstas na baseline `main-experiment-baseline-v1.0`.

## Tag da emenda

Após protocolo, config e testes verdes: tag anotada `sol-extension-amendment-v1.0` no commit da emenda, citando parent `ca441ef` / `main-experiment-baseline-v1.0`. **Não** retag da baseline.

## HOLD

Nenhuma chamada Sol até: commit da emenda + testes + tag `sol-extension-amendment-v1.0` + **GO explícito** de execução (bloco a bloco).
