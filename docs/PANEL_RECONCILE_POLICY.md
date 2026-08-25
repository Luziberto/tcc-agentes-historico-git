# Política operacional — tokens e painel

**Tipo:** otimização operacional (não alteração experimental).  
**Base empírica:** real-case-01 A–D sob v1.2–v1.4 — **4 jobs · 16 fases** com match exato harness ↔ painel em Input, Output, Cache Write, Cache Read e Total (= `service_total`).  
**Tag de evidência:** `real-case-01-complete-v1.0` @ `2e9fe89`.

## Resposta curta

| Pergunta | Resposta |
|----------|----------|
| Precisamos de cada linha detalhada do painel por job? | **Não**, após a calibração acima. |
| O harness já bate com o painel? | **Sim** — `service_total = input + output` = Total Tokens do painel; componentes iguais. |
| Por que `sdk_total` difere? | Soma de novo `cache_read` + `cache_write` já embutidos em `input`. Auditoria apenas. |

## Fontes

| Uso | Fonte |
|-----|--------|
| Tokens científicos por job / fase | **Harness** (`record.json`: `service_total_tokens`, componentes, fases) |
| Limiar / stop | Harness (`token_stop_metric=input_plus_output`) |
| Saldo do pool Included | **Painel** (snapshot) |
| Included vs on-demand; modelo UI; Max Mode; anomalia de cobrança | **Painel** |

## Experimento principal (780 unidades)

Cadência do painel: captura **antes**; verificação após o **primeiro caso** (12 jobs Luna); export **após as 780**. Durante os jobs, só o harness. Detalhe: `docs/MAIN_EXPERIMENT_PROTOCOL.md`.

## Ritmo (piloto, a partir do real-case-02)

Para cada caso (ordem latin-square, um job por vez):

1. **Snapshot do pool** (antes do 1º job do caso).
2. Rodar as **4 condições** sequencialmente: `run` → `evaluate` automático → classificação científica com tokens do harness.
3. **Não** exigir colagem linha-a-linha do painel entre condições.
4. Ao **fechar o caso**: uma reconciliação/painel (CSV ou resumo) + **snapshot do pool** (depois).
5. Parar antes do próximo caso até GO explícito.

### Reconciliação imediata (exceção)

Conferir painel **antes** do próximo job se ocorrer qualquer um:

- erro de harness / `token_stop_triggered`
- mudança de `model_id` ou `model_params`
- Max Mode ≠ No (ou suspeita)
- linha **não** Included / cobrança avulsa
- divergência interna: `service + cache_write + cache_read ≠ sdk_total`
- pedido explícito do pesquisador

## O que não muda

- Desenho A–D, prompts, casos, limiar 2M, variante 1m/medium/false
- Execução sequencial; sem paralelizar condições
- Sem repetir automaticamente por sucesso/falha
- Baselines `experiment-baseline-v1.*` e tags de fechamento de caso **imutáveis** quanto a este texto

## real-case-02 — encerrado

- Ordem: **B → C → D → A** · `case_completed`
- Σ service / painel: **2 505 364** Exact (16 fases)
- Pool: **0.9%** · ~US$ 19.82 · 5.8M UI · `real-case-02-complete-v1.1`
- Tag v1.0 @ `f1c8e55`: prematura, preservada
- real-case-03: autorizado e executado (ver abaixo)

## real-case-03 — encerrado

- Ordem: **C → D → A → B** · `case_completed`
- Σ service / painel: **2 857 543** Exact (16 fases)
- Pool: **1.3%** · ~US$ 19.74 · 8.6M UI · `real-case-03-complete-v1.0`
- Amostra metodológica 12/12; nenhum caso novo sem GO
