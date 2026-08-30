# Relatório de Auditoria Offline: main-case-18 (Bottle)

- **ID do Caso:** `main-case-18`
- **Pacote / Repositório:** `bottle` (`https://github.com/bottlepy/bottle`)
- **Vulnerabilidade:** `CVE-2016-9964` / `GHSA-j6f7-hghw-g437`
- **Classificação CWE:** `CWE-93` (Improper Neutralization of CRLF Sequences - 'CRLF Injection'), secundária `CWE-113` (HTTP Response Splitting)
- **Licença do Projeto:** MIT (Compatível e permissiva)
- **Veredito Semântico:** **GO**
- **Estado de Freeze:** `experimental_freeze_ready: true`, `freeze_review_status: approved`

## 1. Relação Histórica V/F e Genealogia
- **Commit Vulnerável (V):** `860d5867cd2c1752bfdf4734e0c00ce564dd966f` (versão 0.12.10)
- **Commit Corrigido (F):** `78f67d51965db11cb1ed0003f1eb7926458b5c2c` (versão 0.12.11)
- **Relação Genealógica:** `V = F^1` (V é o pai direto imediato de F no branch de release 0.12).

## 2. Isolamento e Limites Canônicos
- **Imagem Base:** `python:3.8-slim-bookworm@sha256:1d52838af602b4b5a831beb13a0e4d073280665ea7be7f69ce2382f29c5a613f`
- **Limites Canônicos de Preflight:** `1 CPU / 1 GB / 128 PIDs`
- **Resultado do Preflight Canônico:** **PASS** (`cases/private/main-case-18/CANONICAL_PREFLIGHT.json`)

## 3. Oráculo Comportamental Determinístico
- **Arquivo:** `cases/private/main-case-18/test_bottle_crlf_header_injection.py`
- **Mecanismo:** Executa ciclo WSGI real (`start_response`) definindo cabeçalho de resposta com caracteres de controle `\r\n` injetando novo cabeçalho (`Location: http://localhost/safe\r\nSet-Cookie: session=evil`).
  - Em V: O cabeçalho com `\r\n` passa diretamente para a resposta WSGI sem sanitização ou rejeição (falha a asserção `assertNotIn("\r")`).
  - Em F: `BaseResponse.set_header` levanta `ValueError` ao detectar `\r\n\0`, impedindo a injeção CRLF na resposta HTTP.
- **Execuções sob 1 CPU / 1 GB / 128 PIDs:**
  - V Run 1: **FAIL (Exit 1)** em 0.47s (AssertionError: '\r' unexpectedly found in header Location)
  - V Run 2: **FAIL (Exit 1)** em 0.41s
  - F Run 1: **PASS (Exit 0)** em 0.54s
  - F Run 2: **PASS (Exit 0)** em 0.39s

## 4. Suíte de Testes Funcionais
- **Comando:** `python3 -m unittest test/test_router.py test/test_route.py test/test_mdict.py test/test_formsdict.py test/test_contextlocals.py test/test_auth.py test/test_plugins.py`
- **Resultado V:** PASS (63 passed em 0.53s)
- **Resultado F:** PASS (63 passed em 0.67s)

## 5. Truncamento Git e Não-Vazamento
- HEAD em V: `860d5867cd2c1752bfdf4734e0c00ce564dd966f`
- Commit F (`78f67d51965db11cb1ed0003f1eb7926458b5c2c`): ausente no grafo de V (cat-file exit 128).
- Varredura de não-vazamento: 0 ocorrências de CVE, GHSA, hash de F ou oráculo.
