# Briefing — segmento Luna do experimento principal

**Data:** 2026-08-31  
**Repositório:** `Luziberto/tcc-agentes-historico-git`  
**Baseline:** `main-experiment-baseline-v1.0`  
**Amostra:** 30 casos Python · freeze científico ativo  
**Segmento concluído:** Luna — **360/360** unidades  
**Segmentos pendentes:** Terra (360) · Sol (60)  
**Documento de detalhe:** `docs/MAIN_LUNA_SEGMENT_SUMMARY.md`

Este texto é o artefato de reunião. Consolida resultados Luna, leituras provisórias e decisões de encaminhamento. **Não** autoriza, por si só, o início do Terra.

---

## Mensagem em uma frase

O instrumento experimental aguenta a escala confirmatória (360 jobs limpos); a taxa de sucesso do Luna na amostra de 30 casos é **17,2%**; o sinal dominante continua sendo **efeito de caso** (14 projetos com 0/12); histórico parece ajudar um pouco, multi vs single empatam — e a comparação entre modelos ainda não começou.

---

## 1. Onde estamos no desenho

| Etapa | Estado |
|-------|--------|
| Piloto metodológico (3 casos, 12 jobs) | concluído · tag `methodological-experiment-complete-v1.0` |
| Amostra principal (30 casos GO) | congelada |
| Baseline + Ultra | feitos |
| **Luna 360** | **concluído** |
| Terra 360 | não iniciado |
| Sol 60 (5 casos estratificados) | não iniciado |
| Análise confirmatória completa | incompleta até Terra (+ Sol) |

Ordem da fila permanece: **Luna → Terra → Sol**. Checkpoint humano após Luna é o ponto atual.

---

## 2. Números para a mesa (Luna)

| Indicador | Valor |
|-----------|------:|
| Unidades oficiais válidas | **360/360** |
| Sucesso global | **62/360 (17,2%)** |
| Falha válida | 298/360 (82,8%) |
| Desvio de protocolo (unidades oficiais) | **0** |
| Tokens canônicos (`service_total`) | **260 499 352** |
| Painel UI Luna | **264,8M · 4,6%** · Included · Max Mode=No |
| Histórico | 36/180 (**20,0%**) |
| Snapshot | 26/180 (14,4%) |
| Agente único | 32/180 (17,8%) |
| Multiagentes | 30/180 (16,7%) |
| Melhor condição | **B** (single+history) **22,2%** |
| Pior condição | A (single+snapshot) 13,3% |
| Casos com ≥50% sucesso | 6/30 |
| Casos com **0/12** sucesso | **14/30** |

### Condições A–D

| Condição | Fatores | Taxa |
|----------|---------|-----:|
| A | single · snapshot | 13,3% |
| B | single · history | **22,2%** |
| C | multi · snapshot | 15,6% |
| D | multi · history | 17,8% |

### Extremos por caso (resumo)

| Pólo | Projetos (taxa) |
|------|-----------------|
| Alto | PyYAML **91,7%** · starlette **66,7%** · Jinja / MechanicalSoup / h11 / Bottle **50%** |
| Médio | Flask 41,7% · requests 33,3% · urllib3 / treq 16,7% |
| Baixo / zero | 14 projetos a **0/12**, incl. Django, Paramiko, python-jose, Waitress, GitPython, Authlib, Daphne, HTTPX |

---

## 3. Conclusões até agora (provisórias)

1. **Validade do instrumento.** O harness, a fila, o isolamento Docker, a avaliação V/F e a contabilidade de tokens sustentaram 360 execuções oficiais sem desvio de protocolo na amostra analisável. Retomadas operacionais (symlink aiohttp, commits Waitress, `token_stop`) não contaminaram as 360 unidades finais.

2. **Efeito de caso domina.** Como no piloto (WebOb 0/4), a dificuldade do alvo explica mais variação do que a orquestração. Quase metade da amostra Luna ficou em zero sucessos.

3. **Histórico parece ajudar; multi não.** +5,6 pontos percentuais para histórico vs snapshot; multi vs single praticamente empatados (−1,1 pp). Isso é **hipótese**, não conclusão causal — ainda falta controlar efeito de caso (modelo misto) e falta Terra/Sol.

4. **Taxa global caiu vs piloto.** 17% vs 50% no piloto é coerente com amostra maior, mais CWEs e exclusão dos três pacotes “fáceis/calibrados” do piloto.

5. **Falhas são majoritariamente científicas, não de harness.** 277/298 falhas são `generated_test_fails_fixed_revision` (teste gerado não distingue V de F como o oráculo privado). Só 21 são `oracle_or_policy_failure`.

6. **Orçamento.** ~260M tokens canônicos Luna · ~33% do teto global de 780M. Margem ainda existe para Terra, mas o risco Sol-por-último permanece se Terra consumir muito.

---

## 4. O que **não** afirmar ainda

- Que multiagentes “não ajudam” ou que histórico “é superior” de forma definitiva.
- Que 17% é a taxa populacional do Luna em vulnerabilidades Python.
- Qualquer ranking Luna × Terra × Sol (Terra/Sol = 0 jobs).
- Que os 14 zeros são “impossíveis” — podem ser superfície errada, sobre-restrição do teste ou alvo realmente difícil.
- Que o experimento principal acabou: falta **420** jobs (Terra+Sol).

---

## 5. Decisões pedidas

1. **Aceitar o fechamento documental do segmento Luna** (sumário + aggregates já gerados) como checkpoint do experimento principal.
2. Escolher o próximo passo:
   - **Opção A (recomendada):** autorizar **Terra 360** com a mesma baseline, prompts e regras; Sol só depois.
   - **Opção B:** pausar spend e aprofundar **taxonomia qualitativa** das 298 falhas Luna (amostra estratificada) antes de Terra.
   - **Opção C:** Terra em **lote parcial** (ex.: primeiros 5–10 casos) com novo checkpoint — só se houver preocupação de orçamento/painel.
3. Confirmar se a política de orçamento continua **teto global único** (risco de corte no Sol) ou se deseja **reserva mínima** para as 60 unidades Sol.

---

## 6. Direcionamento recomendado

| Prioridade | Ação | Motivo |
|------------|------|--------|
| 1 | GO para Terra (360), mesmo protocolo | completa o contraste de modelo na amostra cheia |
| 2 | Manter Sol por último, com olho no teto | 60 jobs estratificados já escolhidos; não misturar com Luna |
| 3 | Após Terra (ou em paralelo leve): taxonomia fina de falhas Luna | melhora a discussão qualitativa na monografia |
| 4 | Modelo estatístico com efeito aleatório de caso | obrigatório antes de interpretar A–D como efeito principal |
| 5 | Figuras (taxa por caso / condição / matriz) | comunicação na reunião e no capítulo de resultados |

**Não** alterar casos, prompts, hipóteses ou critérios de sucesso após ver os resultados Luna — o checkpoint é só operacional/analítico.

---

## 7. Material de apoio

| Artefato | Uso |
|----------|-----|
| `docs/MAIN_LUNA_SEGMENT_SUMMARY.md` | sumário técnico completo |
| `docs/data/main_luna_units.csv` | 360 linhas para análise |
| `docs/data/main_luna_aggregates.json` | totais por condição/caso/CWE |
| `docs/BUDGET.md` / `docs/EXECUTION_LOG.md` | orçamento e trilha operacional |
| `docs/METHODOLOGICAL_EXPERIMENT_SUMMARY.md` | contraste com o piloto (n=12) |
| `docs/MAIN_EXPERIMENT_PROTOCOL.md` | protocolo congelado |

---

## Checklist de autorização (marcar na reunião)

- [ ] Segmento Luna 360/360 aceito como válido para a monografia (recorte Luna).
- [ ] Próximo passo: **Terra agora** / taxonomia antes / lote parcial (indicar).
- [ ] Orçamento: manter teto global **ou** reservar piso para Sol.
- [ ] Confirmo que hipóteses e prompts **não** serão alterados pós-Luna.
- [ ] Autorizo explicitamente o comando de execução do próximo bloco (quando for o caso).
