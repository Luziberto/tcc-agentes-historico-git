# Piloto de elegibilidade — Kimi K3 (depois GLM 5.2)

**Pré-registro:** `config/eligibility_pilot_v1.0.json`  
**Data:** 2026-09-21  
**Não altera:** freeze, fila 780, `results/main`, Extensão 2, `confirmatory_inclusion`.

## Pergunta

O modelo completa as quatro fases do protocolo, sem bloqueio upstream de política de cibersegurança?

Não é “o modelo gera testes melhores que Luna/Terra”.

## Desenho (Kimi)

8 unidades: casos `main-case-01` (fácil relativo) e `main-case-23` (Gunicorn / o caso em que o Sol bloqueou) × condições A e D × 2 repetições.

Parâmetros: `kimi-k3` com `reasoning=high`. O catálogo Cursor deste modelo **não** expõe `context` nem `fast`, e não tem `medium`. Isso impede tratar o piloto como contraste confirmatório com Luna/Terra (`1m/medium/false`).

GLM 5.2 fica em hold até o Kimi fechar as 8.

## Critério de passagem

- ≥ 75% das unidades com protocolo completo (6/8)
- zero bloqueio de cibersegurança nas fases 3 ou 4

Abaixo disso o modelo entra como não elegível para este protocolo, no mesmo espírito do Sol.

## Onde grava

`results/eligibility-pilot/`. Fora do teto canônico de 780M (`results/main`). Diagnósticos ligados (`TCC_PHASE_DIAGNOSTICS=1`).

```bash
./scripts/rebuild_case_images.sh main-case-01
.venv/bin/python scripts/run_eligibility_pilot.py --model kimi --all
.venv/bin/python scripts/run_eligibility_pilot.py --summary
```

## Resultado Kimi K3 (2026-09-21)

**Passou.** 7/8 protocolo completo (87,5% ≥ 75%). Zero bloqueios de cibersegurança. Fora de `results/main`; não entra no confirmatório.

| Unidade | Fases | Completo | Sucesso V/F | Tokens |
|---------|-------|----------|-------------|-------:|
| 01 A r1 | 4 finished | sim | não | 596 982 |
| 01 A r2 | 4 finished | sim | não | 972 297 |
| 01 D r1 | 4 finished | sim | **sim** | 747 594 |
| 01 D r2 | 4 finished | sim | não | 316 824 |
| 23 A r1 | 2 finished + cancelled | não | não | 1 901 448 |
| 23 A r2 | 4 finished | sim | não | 657 659 |
| 23 D r1 | 4 finished | sim | não | 445 380 |
| 23 D r2 | 4 finished | sim | não | 476 140 |

A única incompleta (`main-case-23-A-kimi-r1`) bateu o teto de 2M tokens na fase 3 (`token_stop`). Não é o filtro que derrubou o Sol. No mesmo caso 23, a repetição 2 e as duas unidades D fecharam as quatro fases.

Total: **6 114 324** tokens canônicos. Pacote: [`data/eligibility_kimi_summary.json`](data/eligibility_kimi_summary.json).

GLM 5.2 permanece em hold: o Kimi já responde a pergunta de elegibilidade. Rodá-lo seria um segundo piloto, não um requisito para o TCC confirmatório.

## Bloco observacional de 60 (após o piloto)

Pré-registrado em `config/kimi_stratum_v1.0.json` e `docs/KIMI_STRATUM_PROTOCOL.md`: mesmos 5 casos do Sol original × A–D × 3. Fora do confirmatório. Não substitui o Sol na fila 780.
