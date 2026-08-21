# Próximos passos com o orientador

## Reunião 1 — validar o instrumento

Levar ao orientador:

- pergunta de pesquisa e desenho 2×2;
- critérios V=falha e F=passa;
- distinção entre “um agente persistente” e “quatro agentes isolados”;
- política de não mostrar F, patch ou advisory;
- plano de usar Vul4Py/SEC-bench como fontes, não como resultado pronto;
- orçamento escalonado.

Decisões a registrar: número final de casos, quantidade de repetições, modelos fixos e método estatístico.

## Execução local imediata

1. instalar o projeto e rodar `tcc-pilot doctor`;
2. exportar a chave somente no terminal;
3. rodar `doctor --online` e preencher o ID real de Luna;
4. criar o caso sintético e as imagens;
5. validar a política de ferramentas e executar um tool probe descartável;
6. confirmar que a custom tool foi realmente chamada;
7. conferir tokens e custo do probe;
8. executar o piloto sintético ponta a ponta (`A-pilot-e2e`, `analysis_inclusion=false`);
9. reconciliar saldo no painel do Cursor (data/hora);
10. selecionar e congelar o primeiro caso real (V/F, digests, oráculo sem IA);
11. criar tag `experiment-baseline-v1.0` (ou equivalente);
12. somente então executar A/rep1 experimental no caso real e parar;
13. somente após revisar tokens/custo, avançar B–D / demais repetições conforme orçamento;
14. enviar ao orientador `record.json`, testes gerados e protocolo — sem chave e sem transcrição bruta não sanitizada.

## Estado após o piloto sintético

O harness está validado (`pilot_valid_pass`). A hipótese científica ainda **não** foi testada. Não executar A/rep1 experimental até existir pacote congelado do primeiro caso real e saldo reconciliado. Tokens já registrados no caminho sintético (smoke + probe + piloto) são da ordem de ~261 mil e devem entrar no orçamento mesmo com `analysis_inclusion=false`.

## Marco para escolher os quatro casos reais

Para cada candidato, preencher uma ficha de inclusão e provar, sem IA:

- imagem V constrói;
- imagem F constrói;
- oráculo humano falha em V e passa em F duas vezes;
- suíte funcional passa;
- runtime não precisa de rede;
- licença e reconstrução são documentadas.

O piloto começa somente quando quatro fichas forem aprovadas. Esses quatro casos ficam permanentemente fora dos trinta do experimento principal.

