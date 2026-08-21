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

Candidatos ainda **não** foram escolhidos. Próximos passos operacionais:

1. registrar saldo atual no bloco acima;
2. listar 3–5 candidatos Vul4Py/SEC-bench com CWE **diferente** de path traversal;
3. auditar um deles como `real-case-01` (oráculo ×2, digests, manifesto);
4. usar esse pacote como **modelo de empacotamento**;
5. só depois congelar a amostra completa e a tag `experiment-baseline-v1.0`.

Não “travar” CVEs somente por parecerem simples no advisory. Execute o par de oráculos na máquina do pesquisador antes de escrever `cases/private/oracles.json`.
