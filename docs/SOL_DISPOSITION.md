# Disposição do Sol — após a coleta

**Data:** 2026-09-21  
**Baseline:** `main-experiment-baseline-v1.0` @ `ca441ef4c8f11e2367b26eef70f72509c098e75a`  
**Emenda:** `sol-extension-amendment-v1.0`  
**Não altera:** freeze, fila das 780, tag da baseline, `record.json` já gravados.

## Decisão

Três perguntas ficam separadas.

| Pergunta | Resposta com os dados atuais |
|----------|------------------------------|
| O Sol falhou como modelo? | **Não.** Nas fases que falharam o modelo não chegou a ser consultado: o provedor recusou a requisição antes disso. |
| O protocolo falhou para o Sol? | **Sim, na execução.** 98/120 unidades oficiais não fecharam as quatro fases, porque parte das requisições foi bloqueada por uma guarda de política do provedor. |
| Vale gastar mais cota para recuperar o Sol? | **Não.** Extensão 2 fica fechada. Repetir sob a mesma rota reproduz o bloqueio; reescrever o prompt para contorná-lo trocaria o protocolo depois do resultado. |

A comparação confirmatória do TCC permanece **Luna × Terra**. Isso não é um veredito de que o Sol não gera testes.

A análise de causa raiz está em [`SOL_FAILURE_RCA.md`](SOL_FAILURE_RCA.md). A causa foi confirmada por reprodução em 2026-09-21: as fases em erro retornam `status=error` porque o provedor devolve *"Unable to reach the model provider OpenAI flagged this request for potential high-risk cybersecurity activity"*. A mensagem só trafega no stream do SDK; o `RunResult` não tem campo de erro, e por isso `error_message` ficou vazio nos 207 registros oficiais. Os mesmos prompts passaram 1440/1440 vezes em Luna, o que localiza o bloqueio na rota do `gpt-5.6-sol`, não no material do experimento. A taxa cresce com o papel da fase (82% no `implementer`, 14% no `security_analyst`) e não varia com a condição experimental (41–48%).

| Conjunto | Regra | n |
|----------|--------|--:|
| Confirmatório Luna | quatro fases concluídas | 360/360 |
| Confirmatório Terra | quatro fases concluídas | 356/360 |
| Sol, observação limitada | quatro fases concluídas, cohort original ou Ext1 | 22/120, **0 sucessos** |
| Sol, incompleto técnico | alguma fase com `status=error` e relatório vazio | 98/120 |
| Extensão 2 | não executada | 0 |
| Diagnóstico | mesma pin, mesmos prompts, **fora** de `results/main` | 2 unidades, 5/8 fases bloqueadas pelo provedor |

`confirmatory_inclusion` é verdadeiro só nas unidades Luna e Terra com protocolo completo. Nas 120 unidades Sol oficiais o campo fica falso. `observation_inclusion` marca as 22 unidades Sol de protocolo completo. Elas descrevem o que chegou a ser avaliado. Não estimam o contraste dos três modelos, e 0/22 não autoriza concluir que o modelo é incapaz.

## Diagnóstico, não amostra nova

Duas reproduções de `main-case-23` / A (r1 e r2) foram executadas em `results/sol-diagnostic/`, com as mesmas pins, prompts e parâmetros. O caso 23 não teve nenhuma das 12 unidades oficiais com protocolo completo, e a condição A é a célula mais simples (agente único, snapshot). As imagens `tcc-pilot/main-case-23:{vulnerable,fixed}` foram reconstruídas por `scripts/rebuild_case_images.sh`; os digests diferem do freeze, mas o oráculo mantém V=1 / F=0.

Resultado: 5 das 8 fases bloqueadas, todas com a mesma mensagem do provedor, e as fases 3 e 4 bloqueadas nas duas repetições. Nenhuma fechou o protocolo. A falha é reprodutível e tem causa identificada, o que encerra a pergunta diagnóstica.

Essas unidades não substituem registro oficial, não entram no pacote de 120, não abrem a Extensão 2 e não entram em nenhuma análise. Custaram 76 507 e 219 585 tokens canônicos, fora do contador oficial.

## Por que não reexecutar o bloco nem relaxar o gate

As 208 fases em erro das 98 unidades incompletas têm relatório vazio porque a requisição foi recusada a montante. Não há resposta do modelo para recuperar: reexecutar sob a mesma rota reproduz o bloqueio, como mostrou o diagnóstico. Contar `status=error` como fase concluída mudaria o protocolo depois de ver o resultado, e ajustar o prompt até o filtro liberar seria tanto uma troca de protocolo pós-resultado quanto uma tentativa deliberada de evadir uma guarda de segurança.

A Extensão 2 continua pré-registrada e **não** foi aberta. Ela responderia se insistir produz mais dados, não se o mesmo protocolo controlado compara os modelos. A cota depois da Ext1 estava em cerca de 68%.

## Contabilidade

As fases bloqueadas voltaram com `usage=None`. A mensagem indica que a requisição não chegou ao modelo, então o consumo esperado nessas fases, no provedor, é nulo. Os 25 958 609 tokens canônicos são o total contabilizado pelo harness, não necessariamente o custo real. A leitura anterior, que os tratava como piso, supunha consumo não contabilizado. O export do painel na janela Sol continua sendo a fonte definitiva. O teto de 780M não foi ameaçado.

## O que entra em cada análise

1. **Confirmatória:** Luna 360 e Terra 356. Estimativa em `docs/data/main_confirmatory_glmm.json`, reproduzida por `scripts/fit_confirmatory_glmm.py`.
2. **Sol original e Ext1:** limitação de completude. Cohort e `protocol_complete` permanecem no pacote. Sem interpretação comparativa de desempenho. Sem Extensão 2. Sem nova execução.
3. **Sensibilidade:** a leitura confirmatória não usa Sol. As quatro unidades Terra incompletas já estão fora do conjunto.

O campo `status` de `config/sol_extension_v1.0.json` permanece o valor pré-registro (`pre_registered_hold_execution`). Este arquivo é o registro posterior à coleta.
