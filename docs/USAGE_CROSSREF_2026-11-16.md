# Alinhamento do extend25 e Composer em 16 nov 2026

**Harness:** Grok extend25 fechado; GLM extend25 até `main-case-18` A r1 (98 faltando); **Composer all30** fechou **360/360** em 12 nov.  
**Exports (dois recortes do painel, sem sobreposição de horário):**

| Arquivo | Intervalo UTC | O que cobre |
|---------|---------------|-------------|
| `usage-events-2026-11-16(1).csv` → `docs/data/usage-events-2026-11-16_composer_slice.csv` | 12 nov **00:01 – 13:50** | manhã: GLM on-demand + Composer + uso fora do protocolo |
| `usage-events-2026-11-16.csv` | 12 nov **13:51 – 16 nov 20:13** | tarde/noite: leva GLM 16 nov + resto Included |

**Dólar:** `Cost` = `Included` (sem US$). GLM on-demand continua `job_tokens` × US$ 0,40/M.

## Linha do tempo (12 nov, UTC)

| Início–fim | Rodada no harness | No CSV Included | Leitura |
|------------|-------------------|-----------------|---------|
| 00:03 | — | `composer-2.5` **874 331** | antes de qualquer fila; IDE/sessão |
| 03:47–04:27 | **GLM** extend25, 8 células (`15-B`…`16-A`) | `grok-4.7-xhigh` nas janelas; **0** `glm-5.2-high` | GLM on-demand não aparece neste export Included |
| **05:13–11:19** | **Composer all30**, 360 células, 5 shards | **`composer-2.5-fast` 570 102 228** (1º evento 05:13:53, último 11:04:06) | **pin do bloco** (`fast=true` → linha fast no painel) |
| 06:03 (1 evento) | mesmo bloco (filas paralelas) | `composer-2.5` **498 842** | stack residual na janela; não somar ao pin |
| 11:19–13:50 | harness Composer já encerrado | `xhigh`, bots | cauda do recorte; fora do protocolo Composer |

Log Composer: filas desde **02:13 −03** (= 05:13 UTC), teto **10:20 −03**; último `finished_at` **11:19 UTC**.  
Log GLM manhã: `logs/glm_extend25_rest_20261112T004745.log` (**03:47–04:27 UTC**).

## Cohorts (harness)

| Cohort | Vinculadas | Protocolo | V/F | `service_total` |
|--------|----------:|----------:|----:|----------------:|
| grok_extend25 | 300 | 224 | 100 | 365 262 692 |
| glm_extend25 | **202** / 300 | **152** | **21** | **189 499 817** |
| composer_all30 | **360** | **257** | **75** | **468 315 586** |

## Composer — conciliação por horário

O pin de catálogo é `composer-2.5` com `fast=true`. **Na prática o painel atribui o protocolo à linha `composer-2.5-fast`**, e só entre o primeiro e o último job do harness.

| Medida | Harness | CSV pin (`composer-2.5-fast` nas 360 janelas) |
|--------|--------:|----------------------------------------------:|
| Janela | 05:13:49 – 11:19:35 UTC | eventos 05:13 – 11:04 UTC |
| `service_total` | 468 315 586 | — |
| Tokens Included pin | — | **570 102 228** |
| CSV / harness | — | **1,22** |

Não usar o total bruto do recorte (**570 601 070** = fast + uma linha `composer-2.5` + **874 331** pré-fila) como pin.

Cruzamento: `docs/data/usage_crossref_2026-11-16_composer.csv` · `_composer_summary.json` (`csv_protocol_tokens` = só fast).

## GLM leva 16 nov (export da tarde)

Log `logs/glm_extend25_rest_20261116T130114.log` · **US$ 20,41** · 29 células.

| Medida | Valor |
|--------|------:|
| `glm-5.2-high` no export 13:51+ UTC | 57 763 499 |
| `composer-2.5` nas mesmas janelas GLM | 1 615 074 (stack do agente, não pin) |

## Leitura

1. Token científico da célula: `service_total_tokens`.
2. **Composer all30:** cruzar com recorte `(1)` e contar só **`composer-2.5-fast`** entre 05:13 e 11:19 UTC.
3. **GLM on-demand (manhã de 12 nov):** só harness + `job_tokens`; este CSV não traz `glm-5.2-high` Included.
4. `xhigh`, bots e `composer-2.5` solto (00:03) ficam fora do pin de qualquer rodada do harness.