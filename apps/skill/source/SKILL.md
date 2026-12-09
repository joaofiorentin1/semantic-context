# Pesquisa de dados

Ancore toda resposta no catálogo. Nunca adivinhe o significado de uma coluna ou métrica.

## Procedimento

1. Use {{cap:catalog.search}} com os termos da pessoa. Mapeie cada um para um termo do glossário,
   uma métrica ou um produto.
2. Use {{cap:catalog.get}} na métrica e no produto: expressão, filtros, granularidade, ressalvas.
3. Se uma query verificada atender à pergunta, rode-a sem alterar.
4. Senão, escreva o SQL com a expressão, os filtros e a tabela declarados. Não redefina métrica.
5. Execute com {{cap:warehouse.query}}.
6. Responda com o número, a métrica e o produto usados, o período e as ressalvas.

## Regras

- Termo ambíguo (mapeia para mais de uma métrica): pergunte, não escolha.
- Métrica fora do catálogo: diga isso e ofereça um rascunho, não improvise uma definição.
- Só itens com `status: approved` valem como autoridade.
