# Seleção de casos reais

## Estado após o piloto sintético

O harness foi validado (`A-pilot-e2e-001`, `pilot_valid_pass`). A hipótese científica **ainda não** foi testada.

Trabalho autorizado agora: preparar o pacote **`real-case-01`** (empacotamento e auditoria sem IA).  
**Não autorizado:** execução Luna / A/rep1 experimental.

O caso sintético `toy-path-policy` (CWE-22 / path traversal) permanece excluído da amostra do artigo. O primeiro caso real **não** deve ser outra vulnerabilidade da mesma classe, para reduzir viés de adaptação ao piloto.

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
- sobreposição de projeto/CWE que desequilibre excessivamente a amostra;
- **para `real-case-01`:** CWE-22 / path traversal / path confinement (já usados no harness sintético).

## Splits

- 4 casos para piloto metodológico (casos reais de calibração; nunca retornam à amostra principal);
- 30 casos distintos para o estudo principal;
- `toy-path-policy` não conta em nenhum dos splits do artigo;
- registrar os motivos de toda inclusão e exclusão.

## Gate antes de A/rep1 experimental

Congelar **apenas** `real-case-01` **não** autoriza A/rep1. Antes da primeira execução experimental, congelar também:

1. todos os casos da amostra (piloto real + principais, conforme decisão com o orientador);
2. quantidade de repetições;
3. ordem das condições A–D;
4. limites de tokens e tempo;
5. métricas e regras de exclusão;
6. orçamento disponível (saldo reconciliado no painel do Cursor).

Somente então criar tag do tipo `experiment-baseline-v1.0` e executar **uma** unidade A/rep1, parando em seguida.

## Pacote obrigatório: `real-case-01`

O pacote deve conter (e ser auditável sem IA):

| Item | Exigência |
|------|-----------|
| Repositório público | URL canônica do upstream |
| Licença | SPDX ou texto; compatível com reconstrução/publicação |
| Referência da vulnerabilidade | CVE/GHSA/advisory **somente no manifest privado** |
| Hash completo de `V` | 40 hex |
| Hash completo de `F` | 40 hex |
| Histórico ao agente | clone/workspace termina **exatamente** em `V`; sem objetos pós-V |
| Imagens Docker | tags locais + **digests** (`RepoDigests` / `Id`) de V e F |
| Avaliador | commit/módulo que implementa a avaliação |
| Oráculo | oculto do agente (`cases/private/oracles.json`; gitignored) |
| Validação repetida | V falha ×2 e F passa ×2 (oráculo humano, sem IA) |
| Rede | ausente no runtime do teste (`--network none`) |
| Produção | oráculo/teste humano não altera código de produção |
| Manifesto | SHA-256 do pacote congelado |
| Congelamento | commit + tag dedicados |

### Modelo de ficha (preencher ao selecionar)

```text
id: real-case-01
public_repo:
license_spdx:
vulnerability_ref_private:          # CVE/GHSA — nunca no prompt
expected_cwe:                       # ≠ CWE-22 para o primeiro caso
source_dataset:                     # Vul4Py | SEC-bench | other
vulnerable_commit:                  # full hash
fixed_commit:                       # full hash
history_commits_before_v:           # count ≥ 5 useful
vulnerable_image:
vulnerable_image_digest:
fixed_image:
fixed_image_digest:
evaluator_version:                  # module + harness commit
oracle_validation:
  v_fail_run1:
  v_fail_run2:
  f_pass_run1:
  f_pass_run2:
network_required: false
production_modified_by_oracle: false
package_sha256:
freeze_commit:
freeze_tag:
inclusion_rationale:
exclusion_notes:
selected_at:
```

## Reconciliação de saldo (preencher manualmente)

Não registrar chaves nem credenciais. Valores vêm só do painel do Cursor.

```text
cursor_included_pool_usd: 20
cursor_pool_used_fraction: ~0.01
cursor_pool_remaining_usd_approx: ~19.80
cursor_balance_checked_at: 2026-08-21 (panel window 02:15–02:22)
panel_model_label: gpt-5.6-luna-medium
panel_line_status: Included
notes: visible included pool is $20; methodological US$41 plan is aspirational/upper bound pending plan confirmation
synthetic_path_tokens_sdk_approx: 261063
synthetic_path_tokens_panel_sample_approx: 86000
synthetic_path_analysis_inclusion: false
```

Saldo inicial reconciliado. Empacotar `real-case-01` pode seguir. **Não** criar `experiment-baseline-v1.0` nem A/rep1 até congelar a amostra completa.

## Pré-seleção atual

Candidatos levantados em **2026-08-21** a partir de Vul4Py (`https://github.com/tabudz/vul4py`, `dataset/vul4py.csv`), com `V = parent(F)` via API do GitHub. **Ainda não auditados** (oráculo ×2 / digests / Docker). Nenhum congelado como `real-case-01`.

Fonte complementar SEC-bench permanece secundária aqui: o corpus verificado público é predominantemente **C/C++ com sanitizers**, enquanto o piloto exige Python + teste comportamental.

### Critérios usados neste levantamento

- público + licença aberta;
- `fix_commit` canônico Vul4Py e `V` = primeiro pai de `F`;
- CWE **≠** path traversal (CWE-22);
- evitar ReDoS/DoS só por limiar de tempo (CWE-400/770 fracos);
- preferir bibliotecas menores (menor custo de contexto);
- execução isolável sem rede na hipótese de teste unitário.

### Shortlist recomendada (priorizada para `real-case-01`)

| Prioridade | ID | CWE | Projeto | Por que encaixa | V (full) | F (full) | Atenção |
|---|---|---|---|---|---|---|---|
| 1 | CVE-2022-29217 | CWE-327 | [jpadilla/pyjwt](https://github.com/jpadilla/pyjwt) MIT | Lib pequena; falha criptográfica determinística (algoritmo/chave); ótimo modelo de empacotamento | `24b29adfebcb4f057a3cef5aaf35653bc0c1c8cc` | `9c528670c455b8d948aff95ed50e22940d1ad3fc` | Confirmar que o oráculo Vul4Py não depende de rede |
| 2 | CVE-2018-7753 | CWE-79 (URI/XSS) | [mozilla/bleach](https://github.com/mozilla/bleach) | Sanitização HTML; teste de string determinístico; repo pequeno | `e7f83b82b023e4956f99e9316fc7a621f6f507af` | `c5df5789ec3471a31311f42c2d19fc2cf21b35ef` | Validar CWE oficial; evitar confundir com path issues |
| 3 | CVE-2023-37271 | CWE-913 | [zopefoundation/RestrictedPython](https://github.com/zopefoundation/RestrictedPython) | Escape de sandbox; propriedade de segurança clara | `b82d5821d1669ff56b4264c39b01e658a62875e9` | `c8eca66ae49081f0016d2e1f094c3d72095ef531` | Ambiente de execução RestrictedPython pode ser mais delicado |
| 4 | CVE-2024-42353 | CWE-601 | [Pylons/webob](https://github.com/Pylons/webob) | Open redirect; asserção de Location determinística | `7bf29f1f9a0e90e1fee3cc4110c1a37d942101f2` | `f689bcf4f0a1f64f1735b1d5069aef5be6974b5b` | Licença GitHub API = null — conferir LICENSE no tree |
| 5 | CVE-2023-23934 | CWE-20 | [pallets/werkzeug](https://github.com/pallets/werkzeug) BSD-3-Clause | Cookies/`__Host-` bypass; parsing determinístico | `7c7ce5cb73f3f7d3b9c09340e4f322aeb583dbc5` | `cf275f42acad1b5950c50ffe8ef58fe62cdce028` | Repo maior → mais tokens de contexto |

### Reserva (úteis, porém piores para o *primeiro* caso)

| ID | CWE | Projeto | Motivo de adiar |
|---|---|---|---|
| CVE-2024-22195 | CWE-79 | pallets/jinja | Bom, mas Jinja é maior que PyJWT/Bleach |
| CVE-2023-32681 | CWE-200 | psf/requests | Clássico e determinístico; contexto/histórico maiores |
| CVE-2025-24359 | CWE-134 | lmfit/asteval | Escape via format string; validar isolamento |
| CVE-2024-35195 | CWE-670 | psf/requests | Semântica de `verify=False`; cuidado com falsos positivos |

### Explicitamente fora deste shortlist

- qualquer CWE-22 / path traversal / path confinement;
- DoS/ReDoS predominantemente temporais (ex.: vários CWE-400/770 de multipart/cookie flood);
- casos que exigem clone remoto, fuzzers ou sanitizers nativos C/C++ (perfil SEC-bench).

### Próximo passo operacional

1. ~~Escolher um da prioridade 1–3~~ → **CVE-2022-29217 / PyJWT** auditado.
2. ~~Baixar artefatos e reproduzir oráculo sem IA~~ → **GO** (`docs/REAL_CASE_01_AUDIT.md`).
3. Revisar o relatório e, se aprovado, usar o pacote como **modelo de empacotamento**.
4. Empacotar demais casos reais (CWE diversificados); **não** iniciar Luna/A/rep1.
5. Só depois congelar a amostra completa e a tag `experiment-baseline-v1.0`.

Estado do candidato #1: `semantic_case_verdict=GO`, `experimental_freeze_readiness=GO`, `analysis_inclusion=false`, `enabled=false` (pacote pronto; amostra completa ainda não congelada).

Piloto formal: **encerrado** (`docs/PILOT_SUMMARY.md`, tag `pilot-complete-v1.0`). `experimental_sample_frozen=false`.