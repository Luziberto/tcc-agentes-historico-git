# Dados auditados para a monografia (acesso público)

Esta pasta contém evidências **reproduzíveis e sem credenciais** para o experimento descrito no TCC:

- **Fila principal** nos 30 casos congelados (`config/main_sample_freeze_v1.0.json`): modelos **GPT-5.6 Luna**, **GPT-5.6 Terra** e **GPT-5.6 Sol** (`results/main/`).
- Agregados em `data/` e desfechos por execução em `execucoes.csv` (716 execuções completas Luna+Terra usadas na comparação auditada).
- Registros reduzidos em `records_slim/` (sem transcrições completas de fases; caminhos locais substituídos por `${PILOT_ROOT}`).

## O que não está aqui (de propósito)

- Testes privados de referência e `oracles.json`.
- Workspaces, logs de painel brutos e `artifacts/`.
- Cohorts **não reportados como confirmatórios** na monografia, incluindo **Hydrogen**, extensões Grok/GLM/Kimi/Composer além dos agregados citados no texto (esses blocos exploratórios não são exportados como `record.json` bruto nesta revisão).

## Revisão Git

Use a tag **`monografia-dados-auditados-v1.0`** neste repositório ao citar a versão dos dados no trabalho.

Repositório: https://github.com/Luziberto/tcc-agentes-historico-git

## Conferência rápida

```bash
cd docs/audit_public
python conferir.py   # requer NumPy
```

Compare `data/main_luna_units.csv` e `data/main_terra_units.csv` com `execucoes.csv` (colunas `sucesso_original` / `sucesso_auditado`).

## Manifesto

`MANIFEST.json` lista arquivos e exclusões.