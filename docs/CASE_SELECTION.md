# Seleção de casos reais

## Fontes recomendadas

1. **Vul4Py:** prioridade por oferecer 100 vulnerabilidades Python com ambientes fixados e oráculos de exploração e funcionalidade.
2. **SEC-bench:** complemento para casos reproduzíveis e containerizados de tarefas de segurança em repositórios reais.
3. **Advisory oficial + repositório upstream:** somente quando V/F e o teste humano puderem ser reproduzidos de forma independente.

## Filtro de inclusão

- projeto Python de código aberto;
- revisão vulnerável e revisão corrigida identificáveis;
- build executável em Docker x86_64 sem serviço externo;
- oráculo de segurança determinístico;
- suíte funcional mínima executável;
- correção comportamental observável por teste;
- histórico anterior a V com ao menos cinco commits úteis;
- licença compatível com a reconstrução/publicação planejada;
- sem necessidade de credenciais, internet em runtime ou sistema real.

## Exclusão

- ReDoS medido apenas por limiar de tempo instável;
- vulnerabilidade que exige exploração destrutiva, malware ou alvo de terceiros;
- correção puramente de dependência/versão sem comportamento testável no repositório;
- caso em que o patch ou advisory precisa ser mostrado ao agente;
- build não reproduzível após duas tentativas independentes;
- sobreposição de projeto/CWE que desequilibre excessivamente a amostra.

## Splits

- 4 casos para piloto e depuração da metodologia;
- 30 casos distintos para o estudo principal;
- os 4 do piloto nunca retornam à amostra principal;
- registrar os motivos de toda inclusão e exclusão.

## Pré-seleção atual

Não “travar” CVEs somente por parecerem simples no advisory. Primeiro execute o par de oráculos do dataset. A publicação recente do Vul4Py torna-o a fonte inicial mais eficiente, mas a validade deve ser confirmada na máquina do pesquisador. Gere `cases/private/oracles.json` somente após essa verificação.

## Registro obrigatório ao congelar um caso real

Para cada caso real aceito, além da ficha de inclusão, documentar:

1. hash completo do commit vulnerável `V`;
2. hash completo do commit corrigido `F`;
3. digest da imagem Docker vulnerável;
4. digest da imagem Docker corrigida;
5. versão/commit do avaliador;
6. commit exato do repositório do piloto no momento da execução futura;
7. resultado do oráculo humano sem IA (V falha / F passa, duas vezes).

O próximo artefato a preparar após o piloto sintético é o **pacote congelado do primeiro caso real**, não uma nova execução do Luna em `toy-path-policy`.

