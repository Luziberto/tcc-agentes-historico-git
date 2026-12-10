# Monografia de TCC - UVA

Tema: **Impacto do contexto histórico do Git e da orquestração multiagente na geração de testes executáveis para vulnerabilidades de software**.

Este pacote transforma a proposta original em uma **monografia em desenvolvimento** no modelo LaTeX da Universidade Estadual Vale do Acaraú (UVA). O documento separa:

- piloto metodológico concluído (3 casos, 12 unidades);
- preparação da amostra principal concluída (30 casos GO);
- experimento principal planejado (780 unidades, ainda 0/780).

Nenhum resultado do experimento principal foi inventado. As seções correspondentes estão identificadas como pendentes.

## Estrutura

- **monografia.tex**: arquivo principal;
- **capitulos/**: resumo, abstract, capítulos e apêndices;
- **referencias.bib** e **referencias_adicionais.bib**: bibliografia;
- **figuras/**: brasão e gráficos do piloto;
- **output/pdf/Monografia_TCC_UVA_Em_Desenvolvimento.pdf**: PDF compilado;
- **Proposta_TCC_UVA_Agentes_Historico_Git.pdf**: proposta anterior, preservada apenas como referência.

## Dados a preencher antes da entrega institucional

No início de **monografia.tex**, substitua:

- **[NOME DO ORIENTADOR]**;
- **[NOME DO(A) COORDENADOR(A)]**.

Confirme também a nomenclatura oficial do curso e a composição da banca antes da versão final.

## Compilação

No Overleaf, defina **monografia.tex** como documento principal e selecione pdfLaTeX. Localmente:

    latexmk -pdf -interaction=nonstopmode -halt-on-error monografia.tex

Para limpar arquivos auxiliares:

    latexmk -C

O arquivo local **brazil.ldf** permite compilar em instalações mínimas do TeX Live que não incluem o módulo de português. Uma instalação completa pode usar o módulo oficial normalmente.

## Estado científico em 25 de agosto de 2026

- piloto metodológico: concluído;
- amostra principal: 30/30 pacotes GO e preflight PASS;
- triagens: 33 (30 GO e 3 NO-GO);
- fila: 780 IDs únicos validados em dry-run;
- testes do harness: 58/58;
- execuções principais Luna/Terra/Sol: 0/780;
- amostra congelada e tag principal: não;
- revisão de literatura: narrativa estruturada preliminar, ainda a converter em protocolo sistemático completo.
