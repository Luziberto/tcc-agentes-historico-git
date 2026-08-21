# Seleção de casos reais

## Estado

| Campo | Valor |
|-------|-------|
| `pilot-complete-v1.0` | imutável |
| `experiment-baseline-v1.0` | imutável (A-exp-001 sob este baseline = excluído por desvio de protocolo) |
| **Baseline ativo** | **`experiment-baseline-v1.1`** |
| `experimental_sample_frozen` | true |
| Contagem A/rep1 válida | **ainda não** (aguardando reexecução sob v1.1) |

Documento autoritativo: `docs/EXPERIMENT_BASELINE.md`, `config/sample_freeze_v1.1.json`.

## Amostra

`real-case-01` (CWE-327), `real-case-02` (CWE-79), `real-case-03` (CWE-601) — GO; `counts_toward_article_main_n30=false`.

## Próximo passo

1. Confirmar painel.
2. Executar **somente** `real-case-01` / A / luna / rep 1 sob v1.1 (`token_stop_threshold` ativo).
3. Avaliar; parar; só então autorizar B.
