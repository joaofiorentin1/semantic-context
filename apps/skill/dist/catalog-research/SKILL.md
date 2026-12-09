---
name: catalog-research
description: Responde perguntas de negócio sobre dados usando o catálogo curado. Use quando a pessoa perguntar o que uma métrica significa, qual tabela usar ou pedir um número. Resolve os termos, lê a definição da métrica e do produto, prefere query verificada e só então escreve SQL.
---

# Pesquisa de dados

Ancore toda resposta no catálogo. Nunca adivinhe o significado de uma coluna ou métrica.

## Procedimento

1. Use `mcp__catalog__search` com os termos da pessoa. Mapeie cada um para um termo do glossário,
   uma métrica ou um produto.
2. Use `mcp__catalog__get` na métrica e no produto: expressão, filtros, granularidade, ressalvas.
3. Se uma query verificada atender à pergunta, rode-a sem alterar.
4. Senão, escreva o SQL com a expressão, os filtros e a tabela declarados. Não redefina métrica.
5. Execute com `mcp__warehouse__query`.
6. Responda com o número, a métrica e o produto usados, o período e as ressalvas.

## Regras

- Termo ambíguo (mapeia para mais de uma métrica): pergunte, não escolha.
- Métrica fora do catálogo: diga isso e ofereça um rascunho, não improvise uma definição.
- Só itens com `status: approved` valem como autoridade.
