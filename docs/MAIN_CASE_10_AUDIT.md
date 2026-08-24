# Relatório de Auditoria Offline: main-case-10 (aiohttp)

## 1. Identificação do Caso
- **ID do Caso:** `main-case-10`
- **Pacote / Repositório:** `aiohttp` (`https://github.com/aio-libs/aiohttp`)
- **Vulnerabilidade:** `CVE-2024-52303` / `GHSA-pr4q-584x-rw5w`
- **Classificação CWE:** `CWE-400` (Uncontrolled Resource Consumption / Memory Leak via Middleware Cache Pollution)
- **Licença do Projeto:** Apache-2.0 (Compatível e permissiva)

## 2. Relação Histórica V/F
- **Commit Vulnerável (V):** `158bf304bdd8047eec192540fa5bf7fe3862bffd`
- **Commit Corrigido (F):** `bc15db61615079d1b6327ba42c682f758fa96936`
- **Relação de Parentesco:** O commit V é o pai direto imediato de F no repositório oficial (`git rev-parse bc15db61^ = 158bf304`).

## 3. Isolamento e Ambiente Docker
- **Imagem Base:** `python:3.9-slim-bookworm@sha256:a02e9c5406c416c504d6c9a1a306ff4080c3173f1008d192f953bd20382a2d5c`
- **Justificativa da Versão do Python:** Python 3.9 é a versão padrão estável mínima compatível com `aiohttp` 3.10.x e `yarl>=1.18`.
- **Configuração Adicional:** `AIOHTTP_NO_EXTENSIONS=1` e inclusão do submódulo oficial `vendor/llhttp`.
- **Limites de Execução:**
  - Rede: `--network none`
  - CPU: `--cpus 2.0`
  - Memória: `--memory 2g`
  - PIDs: `--pids-limit 256`
  - Sistema de Arquivos: `--read-only` (com `--tmpfs /tmp:rw,noexec,nosuid,size=64m,mode=1777`)
  - Usuário: `--user 65534:65534` (nobody / unprivileged)

## 4. Oráculo Comportamental Determinístico
- **Arquivo de Teste:** `cases/private/main-case-10/test_system_route_middleware_cache.py`
- **SHA256 do Oráculo:** `e8d46698bde075775410529b295089bc2a913ee9607b92848b583816032f357c`
- **Natureza do Teste:** Valida se as rotas do sistema (`SystemRoute`, como respostas 405 Method Not Allowed onde novos handlers dinâmicos são instanciados por MatchInfoError) poluem o cache de middleware (`_cached_build_middleware` com limite fixo de 1024 entradas). No código vulnerável (V), `_cached_build_middleware` não existe e o cache é infinito e irrestrito (`lru_cache(None)`). No código corrigido (F), `_cached_build_middleware` é limitado e rotas do sistema não entram no cache.
- **Validação de Determinismo:**
  - V tentativa 1: **FAIL** (AssertionError: `_cached_build_middleware` não existe em `web_app`, tempo 0.002s)
  - V tentativa 2: **FAIL** (AssertionError, tempo 0.002s)
  - F tentativa 1: **PASS** (0.011s)
  - F tentativa 2: **PASS** (0.011s)
  - Oráculo estritamente determinístico, sem limiares temporais.

## 5. Suíte de Testes Funcionais
- **Comando:** `pytest -p no:cacheprovider -o addopts="" tests/test_web_middleware.py`
- **Resultado em V:** 115 passed em 1.03s.
- **Resultado em F:** 116 passed em 1.09s.

## 6. Truncamento de Histórico e Não-Vazamento
- **Truncamento Git:** Histórico truncado em V (`158bf304bdd8047eec192540fa5bf7fe3862bffd`). O commit F (`bc15db61615079d1b6327ba42c682f758fa96936`) é inexistente no repositório (`cat-file` retorna código de erro 128).
- **Varredura de Vazamento:** Varredura em toda a árvore de trabalho de V retornou 0 ocorrências de CVE-2024-52303, GHSA, hash de F ou código do oráculo privado.
- **Separação de Visibilidade:** Manifesto divide estritamente `agent_visible` de `evaluator_only`.

## 7. Metadados do Pacote
- **Hash do Pacote:** `4d16716acf6722d7ecbf107f5341ab598c950086185d9bce21bd06138cb9c280`
- **Assistência Pré-Experimental:** Registrada como `gemini-3.7-flash` para empacotamento pré-experimental offline (`human_validation: pending`).

## 8. Veredito Final
- **Veredito Semântico:** **GO**
