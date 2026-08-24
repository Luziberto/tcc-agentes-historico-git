# Próximos passos com o orientador

Documento autoritativo do congelamento atual:

- `docs/EXPERIMENT_BASELINE.md`
- `config/sample_freeze_v1.0.json`
- tag `experiment-baseline-v1.0` (commit `6daa06e`)

Não mover `pilot-complete-v1.0` nem `experiment-baseline-v1.0`.

## Reunião 1 — validar o instrumento

Levar ao orientador:

- pergunta de pesquisa e desenho 2×2;
- critérios V=falha e F=passa;
- distinção entre “um agente persistente” e “quatro agentes isolados”;
- política de não mostrar F, patch ou advisory;
- plano de usar Vul4Py/SEC-bench como fontes, não como resultado pronto;
- orçamento escalonado;
- amostra metodológica real mínima já congelada (3 casos × 4 condições × 1 rep).

Decisões a registrar para o **estudo principal** (rota 2): número final de casos, repetições, modelos e método estatístico — em **novo** baseline, sem mover v1.0.

## Histórico do instrumento (já concluído)

1. instalar o projeto e rodar `tcc-pilot doctor`;
2. tool-probe e piloto sintético (`A-pilot-e2e`, `analysis_inclusion=false`);
3. reconciliar saldo no painel do Cursor;
4. auditar e empacotar `real-case-01`…`03` offline (sem Luna);
5. ~~criar tag `experiment-baseline-v1.0`~~ → **feito**.

## Estado após `experiment-baseline-v1.0`

| Campo | Valor |
|-------|-------|
| Amostra | `real-case-01`, `real-case-02`, `real-case-03` |
| Unidades | 12 (3 × 4 × 1) |
| `counts_toward_article_main_n30` | false |
| `analysis_inclusion_for_experimental_units` | true |
| Modelo | `luna` / `gpt-5.6-luna` |
| Primeira unidade | `real-case-01` / A / rep 1 |

Análise desta amostra: **descritiva/metodológica**, sem alegações estatísticas definitivas.

## Próxima execução (única unidade autorizada agora)

1. Checkpoint local (git limpo, testes, hashes, imagens, oráculos) — sem Luna.
2. `tcc-pilot plan --case real-case-01 --condition A --model luna --repetition 1`.
3. Reconfirmar painel Cursor (UTC) e carregar `CURSOR_API_KEY` só no shell.
4. `tcc-pilot run ... --confirm-spend` **somente** A/rep1.
5. `tcc-pilot evaluate --latest`.
6. **Parar** — não iniciar B/C/D nem outro caso até revisar custo/tokens/validade.

Roteiro detalhado: `PROXIMOS_PASSOS_EXPERIMENTO_TCC` (orientador) alinhado a este baseline.

## Amostra metodológica vs estudo principal

A exigência histórica de “quatro fichas antes de iniciar” foi **superada** pelo baseline atual de **três** casos GO. Esses três casos são o piloto metodológico real (`counts_toward_article_main_n30=false`).

## Experimento principal (em preparação)

Mesmo repositório, nova fase. Protocolo: `docs/MAIN_EXPERIMENT_PROTOCOL.md`.  
Freeze de infraestrutura: `config/main_sample_freeze_v1.0.json` (`experimental_sample_frozen=false` até auditar os 15 casos).  
Supervisor: `tcc-pilot main-plan` / `main-run` — 12 jobs do 1º caso, depois 168 com `--continue-after-first-case`.  
Teto global: **180 000 000** tokens canônicos **provisórios** (`global_canonical_token_budget_frozen=false` até o orientador). Resultados: `results/main/`.  
Shortlist offline (sem Luna): `docs/MAIN_CASE_SHORTLIST.md`. Nenhum dos 15 é GO ainda.

A tag `main-experiment-baseline-v1.0` só depois do empacotamento/hash dos 15 casos (GO do orientador). Não gastar Luna nessa preparação.

Para o artigo principal (~30 casos na rota histórica; **N=15 × 3 reps** na rota atual), escolher com o orientador:

- **Rota 1** — contribuição metodológica/exploratória com esta amostra; ou
- **Rota 2** — ampliar amostra, poder/justificativa, **novo** baseline versionado.

Não reclassificar silenciosamente os 12 jobs da v1.0 como amostra principal após ver os resultados.
