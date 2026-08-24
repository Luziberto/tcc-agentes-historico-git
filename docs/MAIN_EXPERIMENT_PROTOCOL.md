# Protocolo — experimento principal (fase confirmatória)

**Fase:** nova, no mesmo repositório.  
**Não move:** `methodological-experiment-complete-v1.0`, `experiment-baseline-v1.*`, `pilot-batch-supervisor-v1.0`.  
**Não reutiliza como amostra principal:** PyJWT, Bleach, WebOb (`real-case-01`…`03`) nem as 12 execuções do piloto.

## Separação no artigo

1. Desenvolvimento e validação do instrumento.
2. Piloto metodológico com três casos.
3. Ajustes documentados após o piloto.
4. Congelamento do experimento principal.
5. Execução confirmatória: **15 casos novos × 4 condições × 3 repetições = 180 unidades totais** (não 15×180).

Reaproveitamos a engenharia do piloto. Não reutilizamos seus casos e resultados como evidência confirmatória.

## O que reaproveitar

Repositório Git; harness e supervisor; isolamento Docker; condições A–D; prompts, ferramentas e avaliador; Luna `1m` / `medium` / `fast=false`; tokens canônicos `input+output`; classificação sucesso / falha válida / desvio; `skip_completed`; anti-reexecução.

## O que ainda falta para o baseline publicado

A tag `main-experiment-baseline-v1.0` **só deve ser aplicada depois** de:

| Item | Estado neste commit |
|------|---------------------|
| Selecionar e auditar 15 casos novos | **pendente** (offline, sem Luna) |
| Empacotar V/F e oráculos | **pendente** |
| Congelar hashes, imagens e manifesto | **pendente** (`experimental_sample_freeze=false`) |
| Ordem das 180 unidades | **pronta** (regra determinística + lista no freeze) |
| Limite global ≈ 150 milhões de tokens canônicos | **pronto** |
| Supervisor da fila 180 + checkpoint do 1º caso | **pronto** |
| Resultados em `results/main/` | **diretório pronto** |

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

`--dry-run` gera 180 IDs únicos e **não** gasta Luna. `main-run` sem freeze científico GO é recusado (fila draft).

Retomada: `skip_completed` (default). Reexecução paga: `--force-rerun`. Índice: `--from-index`.

## Limites

| Limite | Valor |
|--------|------:|
| Tokens canônicos por job | 2 000 000 |
| Tokens canônicos globais (provisório, configurável) | 180 000 000 |
| Projeção central (piloto) | 116 699 505 |
| Projeção pelo maior job observado | ≈ 164 500 000 |
| Ultrapassagem máxima do teto global | 1 job em voo |
| Custo bruto por job | US$ 2,50 |
| Paralelismo | 1 |
| Auto-retry | nunca |

## Painel Cursor

Não copiar cada linha após cada job. Harness registra por job: input, output, `service_total`, condição, caso, repetição, modelo, parâmetros, resultado, causa de falha, acionamento de limites.

Painel: (1) antes do experimento; (2) após o primeiro caso; (3) export após as 180.

## Encerramento previsto

Tag futura `main-experiment-complete-v1.0` após as 180 unidades e a reconciliação.
