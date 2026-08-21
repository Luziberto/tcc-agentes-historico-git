# Briefing — piloto metodológico (reunião com orientador)

## Mensagem em uma frase

O pipeline funciona e a amostra 12/12 está limpa; **não** vimos efeito marginal de histórico nem de multiagentes; o sinal dominante é **efeito de caso** (PyJWT/Bleach 75% vs WebOb 0%).

## Números para a mesa

| Indicador | Valor |
|-----------|------:|
| Unidades válidas | 12/12 |
| Sucesso global | 6/12 (50%) |
| Tokens canônicos | 7 779 967 |
| Histórico vs snapshot | 3/6 = 3/6 |
| Multi vs single | 3/6 = 3/6 |
| A / D | 66,7% |
| B / C | 33,3% |
| PyJWT / Bleach / WebOb | 75% / 75% / **0%** |
| Pool residual | ~US$ 19,74 de US$ 20 (1,3%) |

## O que pedir ao orientador

1. Concordar em **encerrar o piloto** (tag `methodological-experiment-complete-v1.0`) sem mais Luna.
2. Autorizar planejamento do **experimento principal** com:
   - mais casos;
   - modelo que **controle dificuldade por projeto**;
   - métrica auxiliar de alinhamento ao CWE/oráculo.
3. Discutir se WebOb 0/4 deve **permanecer** na amostra principal (sim, como caso difícil) ou se o desenho precisa de quotas por família CWE.

## O que não afirmar

- Que multiagentes ou histórico “não funcionam” (n pequeno, empate).
- Que D é superior a B/C (hipótese confundível).
- Que 50% é a taxa populacional.

## Material

- Sumário: `docs/METHODOLOGICAL_EXPERIMENT_SUMMARY.md`
- Dados: `docs/data/methodological_units.csv`
- Figuras: `docs/figures/success_by_case.png` (a mais importante)
- Falhas: taxonomia F1–F6 no sumário

## Próximo GO (quando houver)

Consolidar análise / conversar com orientador — **não** consumir cota.
