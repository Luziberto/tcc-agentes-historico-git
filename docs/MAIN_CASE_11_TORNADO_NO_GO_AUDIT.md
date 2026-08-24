# Relatório de Auditoria Offline: main-case-11 (tornado) — NO-GO

## 1. Identificação do Candidato
- **ID do Caso:** `main-case-11`
- **Pacote / Repositório:** `tornado` (`https://github.com/tornadoweb/tornado`)
- **Vulnerabilidade:** `CVE-2024-52804`
- **Classificação CWE:** `CWE-400` / `CWE-1333` (Uncontrolled Resource Consumption / Quadratic Complexity in Cookie Parsing)
- **Licença do Projeto:** Apache-2.0

## 2. Relação Histórica V/F
- **Commit Corrigido (F):** `d5ba4a1695fbf7c6a3e54313262639b198291533`
- **Commit Vulnerável (V):** `294d1353eec00cbe9f4a56972629b350e828456f` (`git rev-parse d5ba4a16^`)

## 3. Análise da Vulnerabilidade e Razão do NO-GO
- **Descrição da Falha:** Em versões vulneráveis, a função `tornado.httputil._unquote_cookie` utiliza um laço manual com regexes sucessivas (`_OctalPatt` e `_QuotePatt`) para processar caracteres de escape e aspas em cookies. Em entradas contendo longas sequências de barras invertidas ou caracteres de escape (ex.: `100.000` repetições de `\\`), o laço apresenta complexidade quadrática $O(N^2)$, consumindo excesso de CPU e bloqueando o event loop do Tornado.
- **Diferença Semântica entre V e F:** O commit de correção substitui o algoritmo quadrático por uma única chamada regex baseada em `re.sub` (`_unquote_sub(_unquote_replace, s)`).
- **Incompatibilidade com o Critério de Oráculo Determinístico:**
  - Ambas as versões (V e F) produzem exatamente a mesma saída de string decodificada funcional para qualquer entrada válida ou maliciosa (`test_unquote` passa com idêntico retorno em V e F).
  - A diferenciação do comportamento de segurança depende exclusivamente do tempo de CPU / tempo de execução consumido ($O(N^2)$ vs $O(N)$), necessitando de uma asserção de limiar temporal (ex.: `self.assertLess(end - start, 1.0)`).
  - Conforme definido na Seção 2 do `docs/MAIN_EXPERIMENT_PROTOCOL.md`, oráculos baseados em limiares de tempo de relógio ou temporização são estritamente proibidos por introduzirem não-determinismo decorrente de jitter de CPU ou variações da máquina hospedeira.
- **Veredito Semântico:** **NO-GO** (Desqualificado; candidato será substituído por reserva qualificada).
