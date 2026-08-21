# Fontes primárias usadas no desenho

- Lee, H.; Zhang, Z.; Lu, H.; Zhang, L. **SEC-bench: Automated Benchmarking of LLM Agents on Real-World Software Security Tasks.** NeurIPS 2025. Código e protocolo: <https://github.com/SEC-bench/SEC-bench>. O trabalho oferece construção de instâncias reproduzíveis, containers e avaliação de geração de PoC/patch por agentes.
- Bui, T. et al. **Vul4Py: Benchmarking Automated Vulnerability Repair in Python with Paired Exploit and Functional Oracles.** arXiv:2608.00692, 2026. <https://arxiv.org/abs/2608.00692>. A fonte é particularmente útil para selecionar Python porque cada caso combina ambiente fixado, oráculo de segurança e suíte funcional.
- Cursor. **Cursor Python SDK.** <https://cursor.com/docs/sdk/python>. Documentação de runtime local, seleção fixa de modelos, restrição de ferramentas, custom tools, transcrições, tokens e `agent.get_usage()`.
- Cursor. **Hooks.** <https://cursor.com/docs/hooks>. Referência complementar para políticas de ferramentas e auditoria em workspaces confiáveis.
- Docker. **None network driver.** <https://docs.docker.com/engine/network/drivers/none/>. Base da execução sem conectividade externa.

## Como essas fontes afetam a contribuição

SEC-bench e Vul4Py já demonstram que ambientes reproduzíveis e oráculos executáveis são necessários. Eles não eliminam a pergunta deste TCC: isolar, no mesmo modelo e nos mesmos casos, o efeito causal do histórico Git anterior a V, da orquestração multiagente e da interação entre ambos na **geração de testes**. O protocolo deve explicitar essa diferença para não apresentar apenas mais um benchmark de agentes.

