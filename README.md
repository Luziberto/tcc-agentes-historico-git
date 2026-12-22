# Piloto do TCC — agentes, histórico Git e testes de segurança

Protótipo experimental para o tema:

> **Impacto do contexto histórico do Git e da orquestração multiagente na geração de testes executáveis para vulnerabilidades de software.**

O controlador executa um desenho fatorial 2×2:

| Código | Orquestração | Contexto |
|---|---|---|
| A | agente único | snapshot atual |
| B | agente único | snapshot + histórico Git até a revisão vulnerável |
| C | squad fixo | snapshot atual |
| D | squad fixo | snapshot + histórico Git até a revisão vulnerável |

Em todas as condições, o modelo deve criar apenas testes. Um teste é aceito quando:

1. executa de forma determinística;
2. **falha** na revisão vulnerável `V`;
3. **passa** na revisão corrigida `F`;
4. verifica comportamento, sem consultar versão, hash, CVE ou conteúdo do patch;
5. não altera código de produção.

## Estado do protótipo

Este pacote contém o controlador, o esquema de dados, as políticas de isolamento, um caso sintético para validar a tubulação e a pré-seleção metodológica dos casos reais. O caso sintético **não entra na amostra do artigo**.

Os casos reais devem ser ativados somente depois de seus dois oráculos serem reproduzidos localmente. O caminho recomendado é selecionar casos Python do Vul4Py e, como fonte complementar, do SEC-bench, mantendo quatro casos exclusivos para o piloto e trinta casos diferentes para o estudo principal.

## Instalação no Manjaro

Pré-requisitos: Python 3.10+, Git e Docker funcionando para o usuário atual.

```bash
cd piloto_tcc_agentes
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
tcc-pilot doctor
```

O comando `doctor` não consome créditos, salvo quando usado com `--online`, que apenas autentica e consulta o catálogo de modelos.

Valide o controlador sem Cursor e sem Docker:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Chave do Cursor

Nunca grave a chave no repositório, em arquivos de caso ou nos resultados. Exporte-a apenas na sessão do terminal:

```bash
read -rsp 'Cursor API key: ' CURSOR_API_KEY
export CURSOR_API_KEY
printf '\n'
tcc-pilot doctor --online --catalog-out artifacts/model_catalog.json
```

Depois, edite `config/models.json` usando IDs que realmente apareçam no catálogo da sua conta. Não use `Auto`: um modelo roteado pode mudar entre requisições e prejudicar a reprodutibilidade.

## Sequência segura do piloto

```bash
# 1. Cria o repositório sintético V/F e seus dois containers.
tcc-pilot make-toy-case --build-images

# 2. Confere as quatro células sem chamar IA.
tcc-pilot plan --case toy-path-policy --model luna

# 3. Executa primeiro apenas A, com teto contábil por fases.
tcc-pilot run --case toy-path-policy --condition A --model luna --confirm-spend

# 4. Avalia automaticamente o teste em V e F.
tcc-pilot evaluate --latest
```

Só depois de A funcionar, execute B, C e D. O runner trabalha com **um job por vez** por padrão para evitar consumo acidental.

## Privacidade e publicação

- Mantenha o repositório privado durante o TCC e convide o orientador como colaborador.
- Nunca faça commit de `.env`, chave, `cases/private/oracles.json`, workspaces ou transcrições brutas.
- Para o artigo, publique código, prompts versionados, manifests anonimizados, hashes e resultados agregados.
- Antes de abrir o repositório, verifique política do evento, licenças dos projetos, redistribuição dos datasets e segredos no histórico inteiro do Git.
- Quando não puder redistribuir código de terceiros, publique scripts que reconstruam os casos a partir dos repositórios oficiais.

## Dados auditados (monografia / TCC)

Os desfechos públicos da fila principal (Luna, Terra e Sol) estão em [`docs/audit_public/`](docs/audit_public/README.md), na tag Git **`monografia-dados-auditados-v1.0`**. O texto LaTeX da monografia **não** é mantido neste repositório até depois do depósito na UVA; veja [`monografia/README.md`](monografia/README.md). Testes privados de referência ficam fora do Git (somente uso local do pesquisador).

Detalhes do protocolo estão em `docs/PROTOCOL.md`.
O experimento principal (30 casos, três modelos, 780 unidades; pré-freeze) está em `docs/MAIN_EXPERIMENT_PROTOCOL.md` e no relatório `docs/MAIN_EXPERIMENT_PREFREEZE_ADVISOR_REPORT.md`.
As fontes primárias e a delimitação da contribuição estão em `docs/REFERENCES.md`.
