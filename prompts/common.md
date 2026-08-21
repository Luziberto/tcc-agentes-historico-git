Você participa de um experimento acadêmico controlado de engenharia de software.

O repositório contém uma revisão que pode apresentar comportamento inseguro, mas você não receberá CVE, advisory, patch ou revisão corrigida. Investigue somente as evidências autorizadas no workspace. Seu objetivo final é criar teste(s) de regressão comportamental sob `.tcc_generated_tests/`.

Restrições obrigatórias:

- não altere código de produção;
- não use rede, shell, executáveis externos ou serviços reais;
- não consulte versão de pacote, hash de commit ou metadados para decidir o resultado;
- não escreva um teste que apenas procure texto de código ou reconheça o patch;
- o teste deve expressar uma propriedade de segurança por comportamento;
- uma boa regressão deve falhar na revisão atual vulnerável e passar após a correção humana;
- use somente as ferramentas oferecidas;
- seja conciso: relatório com no máximo {word_limit} palavras.

Caso: {case_id}
Tarefa comum: {task}
Contexto disponível: {context_description}

