# Relatório pré-freeze — experimento principal (para o orientador)

**Data:** 2026-08-25  
**Repositório:** `piloto_tcc_agentes`  
**Branch:** `feat/main-experiment-draft-infra`  
**Commit do harness neste relatório:** `aab3c8cb12be00270e38ece27cd7caba12ac749b`  
**Estado científico:** preparação técnica concluída; **congelamento ainda não autorizado**  
**Chamadas Luna / Terra / Sol nesta fase:** **0**  
**Tag `main-experiment-baseline-v1.0`:** **não criar agora**  
**Cursor Ultra:** **não assinar agora**

Este documento é o artefato de decisão. Não autoriza execução paga.

---

## 1. Pedido ao orientador

Aprovar, ou devolver com correções, o delineamento abaixo **antes** de qualquer freeze, merge definitivo, baseline ou gasto com modelos experimentais:

1. Amostra principal de **30 casos Python** distintos, com **30/30 GO** técnico offline.
2. Três modelos da mesma família: Luna (30 casos), Terra (30 casos) e Sol (5 casos estratificados).
3. Fila de **780 unidades**: 360 Luna + 360 Terra + 60 Sol.
4. Orçamento da seção 6 (previsão, conservador, teto) e a escolha sobre reserva por modelo.
5. Sequência operacional: freeze científico → tag de baseline → Ultra → 12 jobs Luna do caso 01 → checkpoint → 768 restantes.

Enquanto o freeze não for autorizado, `experimental_sample_frozen` permanece `false` e `tcc-pilot main-run` recusa execução.

---

## 2. O que já está pronto (técnico)

| Item | Estado |
|------|--------|
| 30 casos empacotados (V/F, oráculo determinístico, Docker canônico, truncamento Git) | 30/30 GO |
| Preflight canônico (1 CPU / 1 GB / 128 PIDs, rede `none`) | 30/30 PASS |
| Suíte do harness | 58 testes OK neste commit |
| Condições A–D, 3 repetições, latin square por caso | implementado |
| Checkpoint dos 12 primeiros jobs Luna (`main-case-01`) | implementado |
| Recusa de fila draft e exclusão de PyJWT / Bleach / WebOb | implementado |
| Prompts (hash atual, ainda não congelado como baseline) | `c0127406fb346a582f654d25ff4805161a562679a21e86f12f1840ce250c824c` |
| Fila de 780 IDs, SHA-256 versionado (não só em `artifacts/`) | `docs/data/MAIN_QUEUE_DRAFT_v1.json` |
| SHA-256 canônico da lista de `unit_id` | `f21a28634efc9c7bd48802d1cb1a0a4ae23649186309ac8f290105c036b0cb00` |

Os 30 `package_content_sha256` e a ordem completa dos 780 jobs estão em `config/main_sample_freeze_v1.0.json` (ainda com `experimental_sample_frozen: false`).

Três auditorias NO-GO históricas permanecem no ledger (`sqlparse`, `tornado`, `python-multipart`) e **não** entram na amostra.

---

## 3. O que ainda falta antes da baseline

Estes pontos **não** estão cumpridos. Nenhum deles deve ser atropelado por execução paga.

1. **Aprovação do orientador** para 30 casos, três modelos e 780 unidades.
2. **Fixar IDs e parâmetros exatos de Terra e Sol** no catálogo Cursor (hoje Luna está pinado em `gpt-5.6-luna` / `1m` / `medium` / `fast=false`; Terra e Sol ainda são placeholders).
3. **Registrar no freeze científico** (após o GO), de uma vez:
   - 30 hashes dos pacotes;
   - cinco casos do Sol;
   - ordem completa dos 780 jobs;
   - hash dos prompts;
   - commit do harness;
   - limites individual e global;
   - regras de inclusão, exclusão e interrupção;
   - SHA-256 da fila.
4. **Mesclar o PR na `main`**, repetir testes/preflight e confirmar árvore limpa.
5. **Criar a tag** `main-experiment-baseline-v1.0`.
6. **Só então** assinar o Cursor Ultra e executar os primeiros 12 jobs Luna.

---

## 4. Amostra de 30 casos e cinco casos do Sol

A subamostra do Sol foi escolhida **antes** de qualquer resultado experimental, por estrato de CWE, com exclusão mútua da família `response_header_crlf` (Bottle e Uvicorn não entram juntos; nenhum dos dois foi selecionado para o Sol).

| Caso Sol | Projeto | Estrato |
|----------|---------|---------|
| `main-case-01` | urllib3 | CWE-295 (TLS / rede) |
| `main-case-22` | Django | CWE-89 (injeção) |
| `main-case-23` | Gunicorn | CWE-444 (protocolo / smuggling) |
| `main-case-25` | python-jose | CWE-327 (criptografia) |
| `main-case-28` | PyYAML | CWE-20 / CWE-502 (desserialização) |

Ordem da fila: **360 Luna → 360 Terra → 60 Sol**. O primeiro bloco autorizado, após freeze, é apenas Luna / caso 01 / 12 jobs.

---

## 5. Regras de inclusão, exclusão e interrupção (propostas para o freeze)

**Inclusão na análise principal**

- Somente os 30 casos GO desta amostra.
- Somente unidades executadas após `experimental_sample_frozen=true` e a tag de baseline.
- Condições A–D; três repetições; modelos Luna/Terra conforme a fila; Sol só nos cinco casos acima.

**Exclusão**

- PyJWT, Bleach, WebOb e as 12 unidades do piloto metodológico.
- Casos NO-GO do screening (`sqlparse`, `tornado`, `python-multipart`).
- Jobs com desvio de protocolo (harness, prompts, modelo, isolamento, vazamento). Esses jobs **contam no orçamento**, mas não entram na análise confirmatória.

**Interrupção automática (sem retriar)**

- Desvio de protocolo, contabilidade inválida, mudança de modelo/parâmetros, teto individual de 2 milhões de tokens canônicos por job.
- **Antes de iniciar o próximo job**, se o saldo global restante for insuficiente para o teto individual (o job em curso não é usado como folga extra além da política já definida).
- Falha válida do modelo **não** interrompe a fila.

---

## 6. Orçamento de tokens — recomendação ao orientador

Base empírica do piloto: **7.779.967** tokens canônicos em **12** jobs. A métrica permanece `input + output` (sem contar cache como total canônico).

A previsão central usa aritmética inteira, sem arredondar a média antes de multiplicar:

`7.779.967 ÷ 12 × 780 = 505.697.855`

| Linha | Cálculo | Valor |
|-------|---------|------:|
| Previsão central | 7.779.967 × 780 / 12 | **≈ 506 milhões** (505.697.855) |
| Cenário conservador | escala do maior job observado no piloto (164,5 M × 780 / 180) | **≈ 713 milhões** (712.833.333) |
| Teto operacional proposto | reserva sobre o conservador | **780 milhões** |
| Teto teórico se todos os jobs batessem 2 M | 780 × 2.000.000 | 1,56 bilhão (improvável) |

O teto de **780 milhões é limite operacional provisório, não previsão central**. Ele cobre o cenário conservador com folga, mas **não garante** completar os 780 jobs se Terra ou Sol consumirem sistematicamente mais que Luna. Nesse caso o supervisor deve **parar antes do próximo job**, preservar os registros e reabrir a decisão de orçamento — sem alterar casos, prompts ou hipóteses após ver resultados.

Limite individual por job: **2.000.000** tokens canônicos. Paralelismo: **1**. Auto-retry: **nunca**.

### Risco da ordem Luna → Terra → Sol

A fila executa **primeiro os 360 jobs Luna, depois os 360 Terra, por último os 60 Sol**. Se o teto global se esgotar, o corte cai **sobre o Sol** (e, antes dele, sobre o fim do Terra). Isso não é neutro se houver comparação estatística direta entre modelos: o Sol pode ficar incompleto justamente no subconjunto que deveria contrastar os três.

Pedido explícito ao orientador (escolher uma):

1. **Aceitar o risco** de interrupção no Sol, mantendo um único teto global de 780 M; ou
2. **Reservar orçamento por modelo** no freeze, por exemplo tetos internos mínimos para Terra e para as 60 unidades Sol, de modo que um estouro de Luna não apague a subamostra confirmatória.

Até essa escolha, o harness continua com teto global único e parada antes do próximo job. Reserva por modelo **não** está ativada.

---

## 7. O que se pede para assinar (checklist)

- [ ] Concordo com 30 casos, 3 modelos e 780 unidades.
- [ ] Concordo com os cinco casos do Sol listados na seção 4.
- [ ] Concordo com previsão central 506 M (505.697.855), conservador 713 M e teto operacional 780 M, com parada automática se o saldo global for insuficiente.
- [ ] Sobre o risco Luna → Terra → Sol: aceito interrupção no Sol **ou** autorizo reserva de orçamento por modelo (indicar qual).
- [ ] Autorizo, **depois** de pin de Terra/Sol, merge, testes na `main` e árvore limpa, o freeze científico e a tag `main-experiment-baseline-v1.0`.
- [ ] Autorizo a assinatura do Ultra **somente após** essa tag.
- [ ] Autorizo então o primeiro bloco de 12 jobs Luna, com checkpoint humano antes dos 768 restantes.

Até o preenchimento deste checklist: **zero execuções pagas**.
