# Seleção de casos reais

## Estado do congelamento experimental

| Campo | Valor |
|-------|-------|
| `pilot_execution` | completed (`pilot-complete-v1.0`, imutável) |
| `case_packaging_template` | validated |
| `experimental_sample_frozen` | **true** |
| Baseline | `experiment-baseline-v1.0` (`docs/EXPERIMENT_BASELINE.md`, `config/sample_freeze_v1.0.json`) |

**Autorizado após confirmação de gasto:** somente a unidade `real-case-01` / **A** / luna / `experimental_repetition=1`, depois **parar**.

O sintético `toy-path-policy` permanece fora da amostra (`enabled=false` no freeze).

## Amostra mínima congelada

| Id | Projeto | CWE | Estado |
|----|---------|-----|--------|
| `real-case-01` | PyJWT | CWE-327 | GO; enabled; in freeze |
| `real-case-02` | Bleach | CWE-79 | GO; enabled; in freeze |
| `real-case-03` | WebOb | CWE-601 | GO; enabled; in freeze |

`counts_toward_article` (estudo principal n≈30): **false** — amostra metodológica real.  
Repetições experimentais: **1**. Ordem A–D: quadrado latino por caso (ver baseline).

**Reservas (fora da amostra):** RestrictedPython, Werkzeug.

## Regras

1. Não reexecutar oráculos V/F salvo mudança técnica do pacote.
2. Não mover tags `pilot-complete-v1.0` / `experiment-baseline-v1.0`.
3. Após A/rep1, revisar tokens/custo antes de B–D ou outros casos.
4. CVE/GHSA só em manifests privados / `oracles.json` (gitignored).

## Orçamento (congelamento)

```text
cursor_included_pool_usd: 20
cursor_pool_used_fraction: ~0.01
cursor_pool_remaining_usd_approx: ~19.80
cursor_balance_checked_at: 2026-08-21 (panel window 02:15–02:22)
reconfirm_panel_before_A_rep1: true
synthetic_path_tokens_sdk_approx: 261063
```

Detalhes: `docs/BUDGET.md`, `docs/EXPERIMENT_BASELINE.md`.

## Próximo passo operacional

1. Reconciliar painel Cursor na hora da execução.
2. `cp cases/private/oracles.example.json cases/private/oracles.json` (se ainda não existir) e validar mirrors.
3. Executar **somente** A/rep1 em `real-case-01`.
4. Parar e revisar.
