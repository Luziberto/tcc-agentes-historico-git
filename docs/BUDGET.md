# Plano de uso dos US$ 41

O orçamento é tratado como teto, não como meta de gasto. O SDK registra tokens e dois valores: custo bruto equivalente e valor efetivamente cobrado. Créditos incluídos no plano podem aparecer com cobrança zero; por isso ambos são preservados.

**Não forçar igualdade SDK ↔ painel no total bruto.** Após a correção `input_plus_output`, o painel **Total Tokens** coincide com `service_total_tokens` do harness; `sdk_total_tokens` permanece maior porque recontabiliza cache. Política operacional atual: `docs/PANEL_RECONCILE_POLICY.md` (harness por job; painel no fechamento do caso).

## Etapas

| Etapa | Escopo | Regra de avanço |
|---|---|---|
| 0 | testes unitários e criação dos containers | sem IA |
| 1 | caso sintético, A, modelo econômico | pipeline e logs válidos |
| 2 | caso sintético, B/C/D, mesmo modelo | quatro células válidas |
| 3 | um caso real, A–D, mesmo modelo | custo observado aceitável |
| 4 | quatro casos reais, A–D, modelo econômico | reservar pelo menos US$ 6 |
| 5 | segundo/terceiro modelo em subamostra | somente com saldo medido |

Configuração: teto contábil US$ 35 + reserva US$ 6 (aspiracional). Pool **visível** no congelamento: ~US$ 20 incluídos. Um job por vez.

## Saldo do pool (painel)

| Momento | Pool | Uso | Residual aprox. |
|---------|------|-----|-----------------|
| Freeze v1.0 | US$ 20 | ~1% | ~US$ 19.80 |
| Pós A-exp-001 | US$ 20 | ~1% | ~US$ 19.80 |
| Pós A-rep1 (v1.2) | US$ 20 | ~**1%** (pesquisador) | ~US$ 19.80 |
| Pós B-rep1 (v1.3) | US$ 20 | **reconfirmar %** (linhas Included OK) | **reconfirmar** |
| Pós C-rep1 (v1.4) | US$ 20 | **reconfirmar %** (linhas Included OK · 478 399) | **reconfirmar** |
| Pós D-rep1 (v1.4) | US$ 20 | **~0.5%** (pesquisador; 3.3M tokens UI) | ~US$ 19.90 |
| Pós rc02-B | US$ 20 | (harness; painel no fechamento) | — |
| Pós rc02 B–C–D–A | US$ 20 | **0.9%** · **5.8M** tokens UI · painel jobs **2 505 364 Exact** | **~US$ 19.82** |
| Início rc03 (pré-lote) | US$ 20 | **0.9%** · **5.8M** (snapshot GO) | **~US$ 19.82** |
| Pós rc03 C–D–A–B | US$ 20 | **1.3%** · **8.6M** UI · jobs **2 857 543 Exact** | **~US$ 19.74** |

Tag `real-case-02-complete-v1.0` @ `f1c8e55`: fechamento **prematuro**; **preservada** (imutável).  
Fechamento final: `real-case-02-complete-v1.1` (pool + painel).

Reserva obrigatória US$ 6 permanece.

## Emenda operacional (pós real-case-01)

Calibração: 4 jobs × 4 fases (16) com match exato harness ↔ painel. A partir do real-case-02:

| Momento | Ação |
|---------|------|
| Por job | Tokens científicos = **harness** (não exigir linhas do painel) |
| Início/fim de cada caso | Snapshot do **% / residual** do pool no painel |
| Fim de cada caso | Uma reconciliação/export do painel (opcional CSV) |
| Imediato | Só se anomalia (stop, Max Mode, não-Included, mudança de modelo, accounting inválido) |

Detalhe: `docs/PANEL_RECONCILE_POLICY.md`.

## A-exp-001 — orçamento vs protocolo

| Campo | Valor |
|-------|-------|
| SDK | ≈ 1 403 219 tokens (~5,6× o teto 250 000) |
| Painel | ≈ 705 300 tokens (4 linhas Included) |
| `settled` | false; custo desconhecido ≠ US$0 |
| `token_cap_exceeded` | true |
| `token_cap_enforced` | false (v1.0) |
| `budget_inclusion` | true |
| `analysis_inclusion` | false (`excluded_protocol_deviation`) |
| `counted_experimental_repetition` | null |

Estimativa de lista Luna conservadora sugere que o teto de US$ 2,50/job provavelmente não foi estourado em dólares; o **painel** continua sendo a fonte final do saldo.

## Correção de limiar e métrica

| Baseline | Threshold | Métrica |
|----------|----------:|---------|
| v1.0 | 250 000 | documentado, não aplicado |
| v1.1 | 250 000 | SDK `total_tokens` (duplicava cache) |
| v1.2 | 2 000 000 | SDK `total_tokens` (mesmo problema de métrica) |
| **v1.3** | **2 000 000** | **`input_plus_output`** (canônico = painel) |

A-rep1 (v1.2): service **651 216**; SDK audit 1 296 624; stop não acionado → permanece válido.

Estimativa lista Luna (A-rep1): uncached input 42·0,20/M + CW 57 558·0,25/M + CR 587 850·0,02/M + out 5 766·1,20/M ≈ **US$0,0331** (explica ~1% no pool).

Não usar razão fixa 2×. Pool: ~1% / ~US$19,80 (pesquisador).

## A-rep1 — export detalhado do painel (pesquisador)

Colunas: Input (w/ Cache Write) · Input (w/o Cache Write) · Cache Read · Output · Total · Cost=Included · Model=`gpt-5.6-luna-medium` · Max Mode=No.

| Ordem (aprox. 03:10→03:12) | In+CW | In−CW | Cache Read | Output | Total |
|----------------------------|------:|------:|-----------:|-------:|------:|
| fase ~1 | 51984 | 15 | 92803 | 2441 | 147243 |
| fase ~2 | 968 | 3 | 51984 | 588 | 53543 |
| fase ~3 | 1460 | 6 | 106811 | 1209 | 109486 |
| fase ~4 | 3146 | 18 | 336252 | 1528 | 340944 |
| **Soma** | **57558** | **42** | **587850** | **5766** | **651216** |

### Alinhamento com SDK (mesmo job)

| Campo painel (soma) | Campo SDK | Match |
|---------------------|-----------|-------|
| Input (w/ Cache Write) = 57 558 | `cache_write_tokens` | **exato** |
| Cache Read = 587 850 | `cache_read_tokens` | **exato** |
| Output = 5 766 | `output_tokens` | **exato** |
| In+CW + In−CW + Cache Read = 645 450 | `input_tokens` | **exato** |
| Total painel = 651 216 | — | total “Included” do serviço |
| — | `sdk_total_tokens` = 1 296 624 | = service + cache_write + cache_read (auditoria; **não** canônico) |

Conclusão: total canônico = **input+output** (= painel). Cache é decomposição do input. Não assumir 2× fixo. Pool UI: ainda **~1%** / ~US$19,80.

## Consumo acumulado no painel (luna only; pesquisador)

Export detalhado em 2026-08-21. **Ignorar** linha `auto` (781 585 Total Tokens) — fora do protocolo Luna do piloto.

| Unidade | Linhas painel | Total Tokens (painel) | Notas |
|---------|---------------|----------------------:|-------|
| tool-probe-001 | 1 | 12 772 | Match exato SDK (`cache_write/read/output`) |
| A-pilot-e2e-001 (`toy-path-policy`) | 4 | 73 272 | 4 fases; match exato por fase |
| A-exp-001 (excluída) | 4 | 705 343 | Match SDK componentes |
| A-rep1 contado (v1.2) | 4 | 651 216 | Match SDK componentes; 1 linha (147 243) omitida no último paste parcial, já reconciliada antes |
| **Soma Luna atribuída** | **13** | **1 442 603** | Tudo Included · Max Mode=No |
| Smoke A (`020136Z…`) | — | *(não aparece neste export)* | SDK 91 851; pode ter saído da janela do UI |
| Linha `auto` | 1 | 781 585 | **excluída** da conta do estudo |

### Blocos do paste (ordem UI)

1. A-rep1 (3 de 4 linhas visíveis no paste): 340 944 + 109 486 + 53 543 (= 503 973); falta 147 243.
2. A-exp-001: 489 339 + 46 508 + 45 040 + 124 456 = **705 343**.
3. Piloto: e2e 4 fases + tool-probe 12 772 = **86 044** (coincide com o “~86K / 5 rows” antigo).

Pool UI: ainda **~1%** / ~US$19,80. Não converter Total Tokens do painel em dólares sem tarifa oficial; crédito Included.

## B-rep1 — painel (pesquisador)

Soma Total Tokens = **812 563** (= service_total). Match exato por componente com o harness. sdk_total 1 618 106 só auditoria.

## C-rep1 — painel (pesquisador)

Soma Total Tokens = **478 399** (= service_total). Match exato por componente. sdk_total 945 803 só auditoria.

## D-rep1 — painel (pesquisador)

Soma Total Tokens = **474882** (= service_total). Match exato por componente. sdk_total 939965 só auditoria.

Pool UI: **3.3M** tokens · **0.5%** · `gpt-5.6-luna-medium`.

## real-case-02 B–C–D–A — fechamento de painel

| Campo | Valor |
|-------|-------|
| Σ Total Tokens (harness = painel) | **2 505 364** |
| Match | **exato** nas **16 fases** Luna |
| Status | **Included** |
| Modelo UI | **gpt-5.6-luna-medium** |
| Max Mode | **No** |
| Linhas `auto` | **excluídas** |
| Pool observado em | 2026-08-21 14:43 -03 |
| Uso | **0.9%** |
| Residual estimado | **~US$ 19.82** (`20×(1−0.9/100)`) |
| Tokens UI | **5.8M** |
| Tag v1.0 @ `f1c8e55` | prematura; **preservada** |
| Tag v1.1 | fechamento final |

## real-case-03 C–D–A–B — fechamento de painel

| Campo | Valor |
|-------|-------|
| Σ Total Tokens (harness = painel) | **2 857 543** |
| Match | **exato** nas **16 fases** Luna |
| Status | **Included** |
| Modelo UI | **gpt-5.6-luna-medium** |
| Max Mode | **No** |
| Linhas `auto` | **excluídas** |
| Pool observado em | 2026-08-21 15:10 -03 |
| Uso | **1.3%** |
| Residual estimado | **~US$ 19.74** (`20×(1−1.3/100)`) |
| Tokens UI | **8.6M** |
| Tag | `real-case-03-complete-v1.0` |

## main experiment — Luna segment (painel 30–31/08)

| Campo | Valor |
|-------|-------|
| Unidades oficiais | **360/360** Luna |
| Σ `service_total` (harness, científico) | **260 499 352** |
| Σ Total Tokens painel (com cache) | **264 795 638** (~**264,8M** UI) |
| Linhas Luna no CSV | **1454** |
| Status | **Included** |
| Modelo UI | **gpt-5.6-luna-medium** |
| Max Mode | **No** |
| Uso atribuído a Luna no painel | **4,6%** (264,8M) — snapshot pós-Luna |
| Other Models (agregado UI, pós-Luna) | **5,0%** · 266,8M (Luna 264,8M + Claude 2M) |
| Residual USD pós-Luna | **não lido neste snapshot** (só % por modelo) |
| Próximo bloco | Terra (360) — só com GO explícito |

> Snapshot de cota **pós-Terra** (pesquisador, 2026-09-14): ver secção abaixo — Other Models passou a **463,2M**.

## main experiment — Terra segment (painel export 2026-09-14)

Fonte: `usage-events-2026-09-14.csv` (janela 08–14/09). **Só** linhas `gpt-5.6-terra-medium` entram na conta do estudo. Ignorar `auto`, `grok-bot-*`, Composer, Gemini etc. (ops / fora do protocolo).

| Campo | Valor |
|-------|-------|
| Unidades oficiais | **360/360** Terra (`terra_segment_completed`) |
| Diretórios harness (incl. retries/kills) | **370** (6 logicals com retry; **+10** dirs) |
| Σ `service_total` (harness, **todos** os dirs — orçamento) | **195 665 271** |
| Σ `service_total` (harness, **1 dir/unidade** — estilo Luna CSV: último `evaluated` com st>0) | **191 031 649** |
| Spend só nos dirs não escolhidos (retries/kills) | **4 633 622** |
| Σ Total Tokens painel Terra | **196 428 939** (~**196,4M** UI) |
| Conferência painel | CW 31 986 002 + In−CW 21 399 + CacheRead 161 638 358 + Out 2 783 180 = **Total** (0 linhas inconsistentes) |
| Δ painel − harness (todos dirs) | **+763 668** (~**0,39%**) |
| Linhas Terra no CSV | **1467** (ideal 360×4=1440; **+27** extras = retries/restarts) |
| Status | **Included** (1467/1467) |
| Modelo UI | **gpt-5.6-terra-medium** |
| Max Mode | **No** |
| Janela Terra no painel | 2026-09-13T02:34Z → 2026-09-14T16:28Z |
| Média painel / job oficial | **545 636** (196 428 939 / 360) |

### Acumulado vs plano (teto global 780 M)

| Bloco | Harness canônico (ref.) | Painel Total Tokens |
|-------|------------------------:|--------------------:|
| Luna 360 | 260 499 352 | 264 795 638 |
| Terra 360 (+retries no harness) | 195 665 271 | 196 428 939 |
| **Luna + Terra** | **≈ 456,2 M** | **≈ 461,2 M** |
| Previsão central (780 jobs) | ≈ 506 M | — |
| Conservador | ≈ 713 M | — |
| **Teto operacional freeze** | **780 M** | — |
| Residual até o teto (harness) | **≈ 324 M** | — |
| Sol restante | **60** jobs — **só com GO** | — |

Leitura: Terra saiu **mais barato** que Luna (~196 M vs ~265 M no painel). Soma Luna+Terra (~456 M harness) ainda está **abaixo** da previsão central de 506 M para os 780 jobs e com folga grande até 780 M. Em ritmo Terra (~0,54 M/job), as 60 Sol projetam ~**32 M**; em ritmo Luna (~0,72 M/job), ~**43 M** — ambos cabem no residual.

Política inalterada: teto global único; risco de corte ainda cai no Sol se houver estouro futuro.

### Snapshot de cota do painel (pesquisador, pós-Terra · 2026-09-14)

| Linha UI | Tokens | % exibido no UI |
|----------|-------:|----------------:|
| **Other Models** (agregado) | **463,2M** | **43,9%** |
| `gpt-5.6-terra-medium` | **196,4M** | **38,9%** |
| `gpt-5.6-luna-medium` | **264,8M** | **4,6%** |
| `claude-4-sonnet` | **2M** | **0,4%** |

Conferência aritmética dos **tokens**: 196,4 + 264,8 + 2,0 = **463,2** ✓ (bate com o agregado Other Models e com CSV/Luna doc).

**Atenção às % do UI:** com esses totais, Luna 4,6% e Terra 38,9% **não compartilham o mesmo denominador** (264,8/0,046 ≈ 5,76 B ≠ 196,4/0,389 ≈ 505 M). Confiar nos **contadores de tokens**; tratar as % como rótulos de UI possivelmente misturados (período / bucket / cache de display). Para o plano experimental, a âncora continua sendo Σ painel Luna+Terra ≈ **461,2M** (+ Claude 2M fora do protocolo) e o teto canônico harness **780M**.
