# Relatório de Auditoria Offline: main-case-26 (treq)

- **ID do Caso:** `main-case-26`
- **Pacote / Repositório:** `treq` (`https://github.com/twisted/treq`)
- **Vulnerabilidade:** `CVE-2022-23607` / `GHSA-fhpf-pp6p-55qc`
- **Classificação CWE:** `CWE-200` (Exposure of Sensitive Information to an Unauthorized Actor - Cookie Forwarding on Cross-Domain Redirect)
- **Licença do Projeto:** MIT (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `d89d553240f1c1e434bb137e5ce53877c54285e6` (versão 21.5.0)
- **Commit Corrigido (F):** `1da6022cc880bbcff59321abe02bf8498b89efb2` (merge PR GHSA-fhpf-pp6p-55qc, release 22.1.0)
- **Relação Genealógica:** `V = F^1` (V é o primeiro pai direto linear do commit de merge F).
- **Nuance Documental de Versão:** O texto do advisory menciona a versão 2021.1.0 enquanto o campo de metadados indica release 22.1.0; a auditoria genealógica fundamenta a seleção de V e F diretamente no commit de patch `1da6022` e seu primeiro pai imediato `d89d553`.

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-26/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-26/test_treq_cookie_cross_domain_leak.py`
- **Mecanismo:** Utiliza o mecanismo in-memory de testes da biblioteca (`treq.testing.StubTreq`) para simular uma requisição HTTP inicial para `https://example.com/initial` acompanhada de cookies explícitos (`cookies={"session_token": "secret_abc123"}`), redirecionando (`302`) para um host/domínio divergente (`https://evil.org/redirected`).
  - Em V: Cookies passados como dicionário são convertidos sem escopo de domínio (`requests.cookies.cookiejar_from_dict`), resultando em cookies sem domínio que são reenviados para o destino do redirect (`assertNotIn` falha com Exit 1).
  - Em F: `_scoped_cookiejar_from_dict` vincula os cookies à origem inicial (`example.com`), fazendo com que o `CookieAgent` remova os cookies durante o redirecionamento para `evil.org` (Exit 0).
- **Execuções sob 1 CPU / 1 GB / 128 PIDs:**
  - V Run 1: **FAIL (Exit 1)** em 0.48s (FailTest: Sensitive cookie leaked to cross-domain redirect target)
  - V Run 2: **FAIL (Exit 1)** em 0.42s
  - F Run 1: **PASS (Exit 0)** em 0.40s
  - F Run 2: **PASS (Exit 0)** em 0.41s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider -k "not test_request_data_file and not test_different_domains" src/treq/test/test_client.py src/treq/test/test_response.py src/treq/test/test_auth.py src/treq/test/test_multipart.py src/treq/test/test_testing.py`
- **Resultado V:** PASS (117 passed, 1 deselected em 1.75s)
- **Resultado F:** PASS (117 passed, 2 deselected em 1.69s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `d89d553240f1c1e434bb137e5ce53877c54285e6`
- Commit F (`1da6022cc880bbcff59321abe02bf8498b89efb2`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
