# Leva US$ 20 — extensão dos 25 casos

**Pré-registro:** `config/wave_spend_20_v1.0.json`  
**Data:** 2026-10-12  
**Não altera:** `results/main`, fila 780, `confirmatory_inclusion`, GLMM Luna×Terra.

## Objetivo

Gastar cerca de **US$ 20** na conta nova, calibrar o custo por unidade no painel e começar a extensão observacional (25 casos × 4 × 3 = 300 por modelo), separada dos estratos de 5 casos já feitos.

## Antes de rodar

1. Exportar `CURSOR_API_KEY` da **conta nova** (SDK).
2. Anotar **%** de **Cursor Models** e de **Other Models** no painel (foto ou export).
3. Regra de parada: não passar de **+4,8 p.p.** em **Other Models** nesta leva (`20/420`), salvo se o Grok provar que não debita esse pool.

## Snapshot inicial — conta **US$ 20** (baseline ativo)

| Medidor | Tokens | % |
|---------|-------:|--:|
| Other Models | 787,4K | **0,8%** |
| Composer 2.5 (Cursor Models) | 787,4K | **0,8%** |

Registrado: 2026-10-12 (antes da leva errada) e **reconfirmado** após trocar o `.env` para a chave US$ 20.

**Calibração:** o painel desta conta não publica o denominador em dólar. Depois da **primeira unidade nova** (caso 03+):

`usd_por_ponto ≈ US$ 20 ÷ 100` **só se** 100% = cota inteira do plano; senão use `custo_export ÷ Δ%` do painel.

**Parada prudente nesta conta:** não passar de **~+10 p.p.** em **Other Models** sem checar o painel (~US$ 2 se 1% = US$ 0,20); GLM debita esse pool. Grok debita **Composer** — acompanhar os dois medidores.

O caso `main-case-02` já está completo na conta US$ 400; na US$ 20 **não** reexecutar (runner `skip`).

## Incidente — conta errada (2026-10-12)

A leva `wave_spend_20_20261012` rodou com a chave da conta **US$ 400**, não a de **US$ 20**.

| Bloco | Unidades | Protocolo completo | Sucesso V/F | Tokens harness |
|-------|---------:|-------------------:|------------:|---------------:|
| Grok extend25 (`main-case-02`) | 12 | 12 | 12 | 6 140 952 |
| GLM extend25 (`main-case-02`) | 10 | 10 | 4 | 4 909 160 |

Painel na conta de US$ 400 após a leva (informado pelo pesquisador): Other Models **3,3%** (6,9M), linha `glm-5.2-high` **2,9%** (6,2M).

**Atualização 2026-10-30 (mesma conta US$ 400, extend25):** painel **61,6%** em `glm-5.2-high`, **6,4%** em `grok-4.7-medium`; cruzamento export × timestamps do harness em **`docs/USAGE_CROSSREF_2026-10-30.md`**. A conta US$ 20 permanece para levas calibradas pós-caso-02; o `.env` ativo segue US$ 400 para volume extend25.

Os registros em `results/grok-extend25/` e `results/glm-extend25/` **permanecem válidos** para análise, mas o **dólar** dessa leva pertence à conta de US$ 400. A partir de 2026-10-12T18:06-03, o `.env` aponta para a conta US$ 20; próximas unidades (caso 03+) debitam a conta nova. Células já gravadas do caso 02 são ignoradas pelo runner (`skip`).

## Receita recomendada (dentro de ~US$ 20)

| Ordem | Bloco | Jobs novos | Pool esperado | Comando |
|------|--------|------------|----------------|---------|
| 1 | Grok extend25 | **12** | Cursor Models | ver abaixo |
| 2 | GLM extend25 | **10** | Other Models | ver abaixo |

12 jobs Grok ≈ um caso completo (4 condições × 3 repetições), começando por `main-case-02` na ordem do freeze.  
10 jobs GLM ≈ US$ 7–10 no painel histórico (~US$ 0,75/unidade).

Ajuste os `--limit` depois da **primeira unidade**:

`usd_job ≈ (Δ% Other Models) × 420`

## Comandos

```bash
cd piloto_tcc_agentes

# Plano (sem API)
.venv/bin/python scripts/run_observational_block.py \
  --config config/grok_extend25_v1.0.json --plan

# Leva 1 — Grok (12 unidades novas)
export CURSOR_API_KEY='…'
.venv/bin/python scripts/run_observational_block.py \
  --config config/grok_extend25_v1.0.json --all --limit 12

# Conferir painel; depois leva 2 — GLM (10 unidades)
.venv/bin/python scripts/run_observational_block.py \
  --config config/glm_extend25_v1.0.json --all --limit 10

# Resumo por bloco
.venv/bin/python scripts/run_observational_block.py \
  --config config/grok_extend25_v1.0.json --summary
.venv/bin/python scripts/run_observational_block.py \
  --config config/glm_extend25_v1.0.json --summary
```

Imagens Docker: reconstruir caso se faltar (`./scripts/rebuild_case_images.sh main-case-02`).

## Onde grava

- `results/grok-extend25/` · cohort `grok_extend25`
- `results/glm-extend25/` · cohort `glm_extend25`

Fora do teto canônico de 780M. Não misturar com `grok-stratum` / `glm-stratum` (são reexecuções independentes nos 5 casos Sol).

## Depois da leva

Registrar no `EXECUTION_LOG.md`: snapshot % inicial/final, limites usados, Σ tokens por bloco, bloqueios de cibersegurança. Só então decidir a leva seguinte (mais Grok no pool Cursor ou fechar GLM).

## Duas contas (US$ 20 → US$ 400)

| Conta | Quando usar |
|-------|-------------|
| **US$ 20** | Extensão observacional (casos 03+, Grok/GLM) até a cota incluída acabar |
| **US$ 400** | Voltar quando a de US$ 20 zerar; **não** refazer `main-case-02` (já na conta de US$ 400) |

**Troca 2026-10-27:** `.env` apontando para a conta **US$ 400** (próximas execuções debitam essa conta até nova troca manual).

Troca só no `.env` (`CURSOR_API_KEY`), nunca no git. Em cada mudança: snapshot % **antes** na conta que vai rodar; no TCC, dizer qual painel debitou cada bloco (caso 02 = US$ 400; o restante = conforme a chave ativa).
