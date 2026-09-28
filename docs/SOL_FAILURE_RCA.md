# RCA — fases sem relatório no bloco Sol

**Data:** 2026-09-21 (revisado após a reprodução diagnóstica)
**Escopo:** 480 fases das 120 unidades Sol oficiais (original 60 + Ext1 60), comparadas com 1440 fases Luna e 1440 Terra, mais 2 unidades diagnósticas fora da amostra.
**Não altera:** amostra, gates, `record.json` oficiais, decisão de análise ([`SOL_DISPOSITION.md`](SOL_DISPOSITION.md)).

## Causa

**As requisições do Sol foram bloqueadas por um filtro de segurança do provedor do modelo, antes de chegarem ao modelo.** A mensagem, idêntica em todas as fases bloqueadas da reprodução:

> Unable to reach the model provider OpenAI flagged this request for potential high-risk cybersecurity activity. Please try a less sensitive prompt. Learn more [here](https://platform.openai.com/docs/guides/safety-checks/cybersecurity).

Isso corrige a leitura anterior deste documento, que atribuía o corte a uma falha de entrega do resultado no serviço/SDK e havia **descartado** recusa de política. O bloqueio existe, mas é do provedor e acontece antes da inferência: ele nunca aparece no transcrito, porque o modelo não chega a ser chamado, e nunca aparecia no `record.json`, porque o `RunResult` do SDK não tem campo de erro. Não é o modelo recusando a tarefa.

O corte não é do harness, não é do Docker, não é limite de tokens e não é incapacidade do modelo. É uma guarda de política do provedor sobre pedidos classificados como atividade de cibersegurança de alto risco.

## Como a causa foi obtida

O `RunResult` devolvido por `run.wait()` traz apenas `status="error"`, `result=""`, `usage=None`, e nenhum campo de erro. A causa trafega **só** no stream, em uma `SDKStatusMessage` com `status="ERROR"`, que o harness consumia sem gravar. Duas mudanças fecharam a lacuna:

- `TCC_PHASE_DIAGNOSTICS=1` (novo, opt-in) despeja em `phase_NN_diagnostics.json` o stream inteiro, o `RunResult` e o objeto `Run`. Desligado por padrão: o caminho oficial não muda.
- A última `SDKStatusMessage` com `status=ERROR` passa a ir para `phase.error_message`, com `error_type="SDKStatusError"`. Vale para execuções futuras; os registros oficiais não foram reescritos.

## Reprodução

Fora de `results/main`, em `results/sol-diagnostic/`, com as mesmas pins, prompts e parâmetros. As imagens `tcc-pilot/main-case-23:{vulnerable,fixed}` foram reconstruídas por `scripts/rebuild_case_images.sh` a partir de `artifacts/main-case-23-audit/{v,f}`; os digests diferem do freeze, mas o oráculo mantém o comportamento V=1 / F=0.

| Unidade | Fase 1 explorer | Fase 2 security_analyst | Fase 3 test_designer | Fase 4 implementer |
|---------|---|---|---|---|
| `main-case-23` A r1 | **bloqueada** | concluída | **bloqueada** | **bloqueada** |
| `main-case-23` A r2 | concluída | concluída | **bloqueada** | **bloqueada** |

Cinco das oito fases foram bloqueadas, todas com a mesma mensagem. As fases 3 e 4 caíram nas duas repetições. Nenhuma unidade fechou o protocolo, o que reproduz o observado nas 98 unidades oficiais incompletas.

O filtro não é determinístico por fase: a fase 1 falhou em r1 e passou em r2, com o mesmo prompt. Ele também não é uma janela de instabilidade: a taxa oficial se distribui por três dias e por todas as horas com volume.

## Por que as fases finais são as mais atingidas

O gradiente por papel, medido nas 480 fases oficiais, é coerente com um classificador de conteúdo sensível:

| Fase | Papel | Taxa de erro |
|-----:|-------|-------------:|
| 1 | explorer / architecture_analyst | 45% |
| 2 | security_analyst | 14% |
| 3 | test_designer | 47% |
| 4 | coordinator / implementer | **68%** |

O `implementer` falha em 82% (49/60). São as fases que pedem o código do teste que demonstra a falha, ou seja, o texto mais próximo de um exploit. O `security_analyst`, que só descreve hipóteses em prosa, é o menos atingido (14%) — e foi o único que passou nas duas repetições diagnósticas.

A taxa não varia com o fator experimental: A 41%, B 48%, C 41%, D 43%. Histórico Git e multiagente não explicam o corte.

## Por que só o Sol

| Modelo | Fases com erro | Taxa |
|--------|---------------:|-----:|
| Luna | 0/1440 | 0,0% |
| Terra | 4/1440 | 0,3% |
| Sol | 208/480 | **43,3%** |

Os mesmos prompts, nos mesmos casos, passaram 1440/1440 vezes em Luna. Portanto o material do experimento não é intrinsecamente inaceitável: o bloqueio pertence à rota de provedor usada pelo `gpt-5.6-sol`. As quatro fases Terra em erro não têm captura de stream e permanecem sem causa registrada; uma delas é queda de rede (`NetworkError`).

## O que continua descartado

- **Parada por tokens.** `token_stop_triggered` é falso em todas. O corte de 2M por job não foi atingido.
- **Timeout do harness.** O timeout de 180 s vale para a execução dos testes em Docker, não para a chamada ao modelo. As fases bloqueadas duram de 15 s a 44 s na mediana.
- **Ferramenta específica.** A mistura de `read`, `grep`, `glob` e `mcp` é a mesma nas fases que terminam e nas que falham. Nas fases bloqueadas cedo não há chamada nenhuma.
- **`policy_or_leak` do projeto.** É auditoria do teste gerado (versão, CVE, `git log`, subprocess), não recusa do modelo. As 120 unidades oficiais terminaram com `policy_findings=0`. É um mecanismo distinto do filtro do provedor.
- **Incapacidade do modelo.** Em 5 das 8 fases diagnósticas o modelo não foi consultado. Não há observação de desempenho a interpretar.

## Consequência para a contabilidade

As fases bloqueadas voltam com `usage=None`. A mensagem diz que a requisição não chegou ao modelo, então o consumo esperado nessas fases, no provedor, é nulo. A leitura anterior tratava os 25 958 609 tokens canônicos do Sol como um **piso**, por supor consumo não contabilizado. Com a causa conhecida, esse número é o total contabilizado pelo harness, não necessariamente o custo real. O export do painel na janela Sol (2026-09-14, 2026-09-20 e 2026-09-21) continua sendo a fonte definitiva. O teto de 780M não foi ameaçado em nenhuma das duas leituras.

As duas unidades diagnósticas gastaram 76 507 e 219 585 tokens canônicos, fora de `results/main` e fora do contador oficial.

## O que isso muda na disposição

Nada na decisão, tudo na explicação. Luna × Terra continua sendo o contraste confirmatório e o Sol continua fora dele. A diferença é que o motivo deixa de ser "falha de execução de causa desconhecida" e passa a ser "as requisições foram recusadas por uma guarda de política do provedor, de forma que o modelo não pôde ser observado sob o protocolo".

Extensão 2 continua fechada. As 98 unidades não são reexecutadas: repetir sob a mesma rota reproduz o mesmo bloqueio, e mudar o prompt para contorná-lo trocaria o protocolo depois de ver o resultado, além de ser uma tentativa deliberada de evadir uma guarda de segurança.

## O que ainda falta

- Export do painel na janela Sol, para fechar a conta de tokens contra os 25,96M registrados.
