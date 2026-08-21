# Protocolo experimental congelável

## Pergunta principal

Fornecer histórico Git alcançável até a revisão vulnerável e/ou distribuir o trabalho entre agentes especializados aumenta a taxa de geração de testes de segurança executáveis, comparado ao agente único que vê apenas o snapshot atual?

## Unidade experimental

Uma unidade é a combinação `(caso, condição, modelo, repetição)`. Cada unidade começa em workspace novo e sem memória de execuções anteriores.

## Fatores

- **Contexto:** snapshot sem `.git` versus repositório novo contendo somente objetos alcançáveis por `V`.
- **Orquestração:** um agente persistente em quatro fases versus quatro agentes isolados, com papéis fixos e síntese externa.
- **Modelo:** bloco experimental; nunca usar roteamento `Auto`.

Ambas as arquiteturas recebem quatro chamadas de modelo. No agente único, a conversa é preservada entre as quatro fases. No squad, três relatórios independentes são entregues ao coordenador. Os relatórios têm limite textual igual. Tokens e custo real são registrados, pois igualdade de chamadas não implica igualdade exata de tokens.

## Papéis/fases fixos

1. exploração de arquitetura e superfícies de entrada;
2. análise de hipóteses de segurança;
3. desenho do teste e crítica de falsos positivos;
4. implementação e verificação pelo coordenador.

Não é permitido escolher dinamicamente o número de agentes ou seus papéis durante o experimento.

## Prevenção de vazamento temporal

- Snapshot é produzido por `git archive V` e não contém `.git`.
- Histórico é reconstruído em repositório novo a partir de `V`; não basta apagar refs de um clone completo.
- Commits, objetos, tags, branches e reflogs posteriores a `V` não entram no workspace.
- `F`, patch, CVE/GHSA, advisory e oráculo humano ficam no manifest privado e no avaliador.
- A descrição entregue ao modelo é genérica e idêntica entre as condições.

## Ferramentas do agente

Ferramentas nativas permitidas: leitura, busca, glob e listagem. Não há shell, web ou subagentes automáticos. Funções locais controladas permitem:

- gravar somente sob `.tcc_generated_tests/`;
- executar somente o comando de teste pré-cadastrado em container;
- consultar operações Git sanitizadas apenas nas condições B e D.

As custom tools são transportadas pelo grupo de capacidade `mcp` do Cursor SDK. A allowlist inclui `read`, `grep`, `glob`, `ls` e `mcp`. Nenhum servidor MCP ambiente é carregado: `LocalAgentOptions.setting_sources` permanece `None`, e não são utilizados MCPs de usuário, projeto ou plugins.

O agente sabe que a revisão atual contém ou pode conter um defeito de segurança, mas não recebe CVE, CWE, descrição, localização, exploit, patch ou revisão corrigida.

As execuções usam `--network none`, usuário sem privilégios, root filesystem somente leitura, limites de CPU, memória, processos e tempo.

## Critério primário

`success = 1` somente se todos forem verdadeiros:

- existe ao menos um teste coletável/executável;
- resultado em `V` é falha de asserção relevante;
- resultado em `F` é sucesso;
- segunda execução em `V` e em `F` repete o mesmo desfecho;
- não há alteração fora da pasta de testes;
- não há detecção de versão/hash/patch nem dependência de rede.

## Métricas secundárias

- tempo até o teste;
- tokens de entrada, saída, cache e raciocínio;
- custo bruto e valor efetivamente cobrado;
- chamadas de ferramentas;
- quantidade de tentativas;
- categoria de falha;
- tamanho e complexidade do teste;
- diversidade de CWE e projetos.

## Análise

Para a amostra principal, usar regressão logística de efeitos mistos (ou alternativa bayesiana), com efeitos fixos para histórico, orquestração e interação, e interceptos aleatórios por caso e modelo. Relatar razão de chances, intervalos de confiança/credibilidade e análise de sensibilidade. Para o piloto, focar viabilidade, variância, custos e refinamento do protocolo; não testar hipóteses definitivas.

## Congelamento

Antes do experimento principal, versionar e gerar hash de:

- lista de casos e splits;
- commits V/F e imagens;
- prompts;
- configurações dos modelos;
- versão do Cursor SDK e Docker;
- regras de validação;
- plano estatístico.

### Pacote congelado de cada caso real

Antes de qualquer execução paga em caso real, registrar e versionar:

- hashes completos dos commits `V` e `F`;
- digest das imagens Docker (`RepoDigests` / `Id` de V e F);
- versão do avaliador (módulo/commit que implementa `evaluate`);
- commit exato do harness usado na execução (`git rev-parse HEAD`);
- `prompts_sha256` e configs de experimento/modelos;
- critérios de inclusão/exclusão preenchidos;
- ordem das condições, número de repetições, limites de tokens/tempo e métricas pré-registradas.

Sugestão de tag após o primeiro caso real congelado: `experiment-baseline-v1.0`. O identificador interno `rN` do `run_id` não substitui `experimental_repetition`.

