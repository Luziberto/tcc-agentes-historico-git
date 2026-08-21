# Repositório privado e abertura posterior

## Durante o TCC

- Crie um repositório privado.
- Convide o orientador com permissão de leitura ou escrita, conforme o fluxo de revisão.
- Use issues/milestones para registrar mudanças do protocolo.
- Proteja a branch principal e marque versões do piloto.
- Nunca envie a chave do Cursor ao orientador; cada pessoa usa a própria credencial se precisar executar.

## Antes de tornar público

1. confirme se o evento permite abrir o artefato na submissão ou apenas após aceitação;
2. faça varredura de segredos em todo o histórico, não só no último commit;
3. remova transcrições que contenham caminhos locais, código não redistribuível ou dados pessoais;
4. publique manifests públicos sem F/CVE durante avaliações cegas, se exigido;
5. confira licenças e cite datasets e projetos upstream;
6. gere release imutável, DOI (por exemplo, Zenodo) e hashes das imagens/configurações;
7. publique resultados brutos sanitizados e script de análise.

Se uma chave entrar no Git, apenas apagar o arquivo não basta: revogue a chave imediatamente e reescreva o histórico antes de abrir o repositório.

