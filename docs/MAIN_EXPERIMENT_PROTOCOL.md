# Protocolo — experimento principal (fase confirmatória)

**Fase:** nova, no mesmo repositório.  
**Não move:** `methodological-experiment-complete-v1.0`, `experiment-baseline-v1.*`, `pilot-batch-supervisor-v1.0`.  
**Não reutiliza como amostra principal:** PyJWT, Bleach, WebOb (`real-case-01`…`03`) nem as 12 execuções do piloto.

## Separação no artigo

1. Desenvolvimento e validação do instrumento.
2. Piloto metodológico com três casos.
3. Ajustes documentados após o piloto.
4. Congelamento do experimento principal.
5. Execução confirmatória: **30 casos × (Luna 12 + Terra 12) + 5 casos Sol × 12 = 780 unidades**. Os 15×4×3=180 eram o recorte Luna da primeira metade; não são um experimento separado.

Reaproveitamos a engenharia do piloto. Não reutilizamos seus casos e resultados como evidência confirmatória.

## O que reaproveitar

Repositório Git; harness e supervisor; isolamento Docker; condições A–D; prompts, ferramentas e avaliador; Luna `1m` / `medium` / `fast=false`; tokens canônicos `input+output`; classificação sucesso / falha válida / desvio; `skip_completed`; anti-reexecução.

## O que ainda falta para o baseline publicado

A tag `main-experiment-baseline-v1.0` **só deve ser aplicada depois** do GO do orientador e do freeze científico. Relatório de decisão: `docs/MAIN_EXPERIMENT_PREFREEZE_ADVISOR_REPORT.md`.

| Item | Estado |
|------|--------|
| Auditar e empacotar 30 casos | **30/30 GO técnico** (pré-freeze) |
| Cinco casos do Sol estratificados | **draft** (lista no freeze; não congelada) |
| Fila 780 IDs + SHA-256 versionado | **draft** (`docs/data/MAIN_QUEUE_DRAFT_v1.json`) |
| Pin de Terra e Sol no catálogo | **pendente** |
| `experimental_sample_frozen=true` | **false** |
| Tag `main-experiment-baseline-v1.0` | **proibida até o freeze** |
| Ultra e 12 jobs Luna | **proibidos até a tag** |

Critério de seleção: Python, oráculo V=falha e F=passa reproduzível, CWE distinto quando possível, **exclusão explícita** dos três pacotes do piloto. Candidatos do freeze metodológico (RestrictedPython, Werkzeug) podem entrar na auditoria, não estão pré-aceitos.

## Como deve funcionar (após GO do orientador)

1. Empacotar e auditar os 15 casos offline (zero Luna).
2. Congelar amostra, parâmetros, prompts, ordem e orçamento; então aplicar a tag `main-experiment-baseline-v1.0`.
3. Captura do painel Cursor: pool, percentual, modelo, saldo.
4. Executar o **primeiro caso completo** (12 jobs).
5. Verificação de segurança no painel. Se não houver desvio de protocolo, o caso conta.
6. Liberar os 14 casos restantes (**168 jobs**) sem aprovação entre eles.
7. Após as 180: export detalhado do painel e captura final; reconciliar com o harness (como no piloto).

O supervisor só interrompe por **anomalia técnica**. Falha válida do modelo **não** interrompe a fila.

## CLI

```bash
tcc-pilot main-plan --dry-run
tcc-pilot main-plan
tcc-pilot main-run --confirm-spend
# após GO do primeiro caso (12/12):
tcc-pilot main-plan --continue-after-first-case
tcc-pilot main-run --confirm-spend --continue-after-first-case
```

`--dry-run` gera 780 IDs únicos e **não** gasta Luna/Terra/Sol. A lista versionada e o SHA-256 estão em `docs/data/MAIN_QUEUE_DRAFT_v1.json` (`artifacts/` é ignorado pelo Git). `main-run` sem freeze científico GO é recusado (fila draft).

Retomada: `skip_completed` (default). Reexecução paga: `--force-rerun`. Índice: `--from-index`.

## Limites

| Limite | Valor |
|--------|------:|
| Tokens canônicos por job | 2 000 000 |
| Tokens canônicos globais (provisório, não é previsão) | 780 000 000 |
| Previsão central (7.779.967 × 780 / 12) | ≈ 506 000 000 |
| Cenário conservador (maior job × 780) | ≈ 713 000 000 |
| Ultrapassagem máxima do teto global | 1 job em voo |
| Custo bruto por job | US$ 2,50 |
| Paralelismo | 1 |
| Auto-retry | nunca |

## Painel Cursor

Não copiar cada linha após cada job. Harness registra por job: input, output, `service_total`, condição, caso, repetição, modelo, parâmetros, resultado, causa de falha, acionamento de limites.

Painel: (1) antes do experimento; (2) após o primeiro caso (12 Luna); (3) export após as 780.

## Encerramento previsto

Tag futura `main-experiment-complete-v1.0` após as 780 unidades e a reconciliação.
