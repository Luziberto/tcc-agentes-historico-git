# Relatório de Auditoria Offline: main-case-21 (Flask)

- **ID do Caso:** `main-case-21`
- **Pacote / Repositório:** `Flask` (`https://github.com/pallets/flask`)
- **Vulnerabilidade:** `CVE-2023-30861` / `GHSA-m2qf-hxjv-5gpq`
- **Classificação CWE:** `CWE-539` (Use of Persistent Cookies Containing Sensitive Information)
- **Licença do Projeto:** BSD-3-Clause (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `9532cba45d2339e90ebf04f178b1e4f2064e7328` (versão 2.3.1 / início 2.3.2)
- **Commit Corrigido (F):** `8705dd39c4fa563ea0fe0bf84c85da8fcc98b88d` (versão 2.3.2)
- **Relação Genealógica:** `V = F^1` (V é o pai direto linear de F no branch de desenvolvimento de release 2.3).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.10-slim-bookworm@sha256:7ed92b32353e8d8bd865b5ba811e0315d3999c3b57b1c2df2b504a359d4a1707`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-21/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-21/test_flask_permanent_session_vary_cookie.py`
- **Mecanismo:** Reproduz as condições estritas do advisory: sessão permanente (`session.permanent = True`), refresh de sessão habilitado por padrão (`SESSION_REFRESH_EACH_REQUEST = True`), e requisição subsequente onde a sessão não é acessada nem modificada na view (`session.accessed == False`).
  - Em V: O cookie de sessão tem sua data de expiração atualizada, mas Flask omite o cabeçalho `Vary: Cookie` da resposta (`Vary` ausente ou vazio), permitindo que caches e proxies intermediários armazenem e sirvam respostas privadas a outros usuários (CWE-539).
  - Em F: `SecureCookieSessionInterface.save_session` adiciona deterministicamente `response.vary.add("Cookie")` sempre que um cookie de sessão é definido, renovado ou limpo.
- **Execuções sob 1 CPU / 1 GB / 128 PIDs:**
  - V Run 1: **FAIL (Exit 1)** em 0.35s (AssertionError: 'cookie' not found in [])
  - V Run 2: **FAIL (Exit 1)** em 0.35s
  - F Run 1: **PASS (Exit 0)** em 0.33s
  - F Run 2: **PASS (Exit 0)** em 0.34s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m pytest -o addopts="" -p no:cov -p no:pytest_cov -p no:cacheprovider tests/test_basic.py tests/test_converters.py tests/test_helpers.py tests/test_blueprints.py`
- **Resultado V:** PASS (219 passed em 0.66s)
- **Resultado F:** PASS (220 passed em 0.67s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `9532cba45d2339e90ebf04f178b1e4f2064e7328`
- Commit F (`8705dd39c4fa563ea0fe0bf84c85da8fcc98b88d`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
