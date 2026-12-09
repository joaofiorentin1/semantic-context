# Entenda em 5 minutos

Este texto é para quem não é da área técnica. Não precisa saber programar para entender o que este
projeto faz nem para contribuir com ele.

## O problema, com um exemplo

Imagine que você pergunta a duas pessoas diferentes da empresa: **"quanto vendemos no mês?"**

- A primeira soma tudo o que os clientes pagaram.
- A segunda desconta os descontos e as devoluções.
- Uma terceira ainda tira o frete.

Todas responderam com boa-fé, e os três números são diferentes. Ninguém mentiu: a palavra
"vendas" significa coisas diferentes para cada uma.

Agora troque as pessoas por uma **inteligência artificial** que responde perguntas sobre os dados
da empresa. Ela é rápida e parece muito segura, mas sem ajuda ela também **adivinha** o que
"vendas" quer dizer. E quando adivinha errado, não avisa: entrega um número bem formatado, que
parece certo e está errado.

## A solução: um "dicionário oficial" da empresa

Este projeto é esse dicionário. Ele guarda, em arquivos de texto simples, o **significado oficial**
de cada coisa que a empresa mede:

| O que está no dicionário | Em palavras simples | Exemplo |
|---|---|---|
| **Glossário** | O que cada palavra do dia a dia significa | "receita" quer dizer receita líquida |
| **Métricas** | A conta exata por trás de cada número | receita líquida = valor do pedido, menos descontos, menos estornos |
| **Produtos de dados** | Qual tabela é a fonte confiável e o que cada coluna guarda | a tabela `orders` tem uma linha por pedido |
| **Consultas verificadas** | Perguntas comuns com a resposta já testada e aprovada | "receita líquida por mês" |
| **Artigos** | Regras de negócio explicadas em texto | "o estorno é permitido por 30 dias" |
| **Responsáveis** | Quem responde por cada área e aprova mudanças | a líder de analytics de vendas |

Antes de responder, a IA **consulta o dicionário**. Em vez de adivinhar, ela usa a definição
oficial, a conta aprovada e a tabela certa. E, ao responder, diz qual definição usou.

## O que muda na prática

| Sem o dicionário | Com o dicionário |
|---|---|
| Cada resposta pode usar uma definição diferente | Toda resposta usa a mesma definição |
| Dois relatórios mostram números diferentes e ninguém sabe por quê | A diferença tem explicação: o relatório diz qual métrica usou |
| O conhecimento fica na cabeça de poucas pessoas | O conhecimento fica escrito, revisado e acessível |
| Dá para errar sem perceber | Erros aparecem na revisão, antes de chegarem à IA |

## Quem faz o quê

```mermaid
flowchart TD
    A["Qualquer pessoa<br/>sugere uma definição ou correção"] --> B["Verificação automática<br/>confere se está completo e sem contradição"]
    B --> C["Responsável pela área<br/>lê e aprova ou pede ajuste"]
    C --> D["Definição aprovada<br/>passa a valer"]
    D --> E["A IA passa a usar<br/>a nova definição"]
```

1. **Qualquer pessoa** pode sugerir uma definição nova ou uma correção.
2. Uma **verificação automática** confere se a sugestão está completa e não contradiz nada que já
   existe.
3. O **responsável pela área** lê e decide: aprova ou pede ajuste.
4. Só depois de aprovada a definição passa a valer para a IA.

A IA pode ajudar a escrever sugestões, mas **quem aprova é sempre uma pessoa**.

## Perguntas frequentes

**Isso substitui os relatórios e dashboards?**
Não. Ele garante que relatórios, dashboards e a IA falem a mesma língua.

**Preciso saber programar para contribuir?**
Não para ler e propor definições em texto. Os arquivos são texto organizado, e o fluxo de
revisão é o mesmo de qualquer documento colaborativo. A parte técnica (verificação, geração dos
arquivos para a IA) já está pronta e roda sozinha.

**A IA vai inventar menos?**
Ela deixa de adivinhar o significado dos termos que estão no dicionário. Se algo não está lá, a
orientação é dizer isso e propor uma definição, não improvisar.

**E se uma definição mudar?**
Muda-se o arquivo, passa pela revisão do responsável e, depois de aprovada, vale para todos. O
histórico fica guardado: dá para ver quem mudou o quê e quando.

**Os dados deste repositório são reais?**
Não. Tudo aqui é fictício e serve como exemplo (domínio `example_sales`).

## Pequeno glossário

| Termo | Significa |
|---|---|
| **Camada semântica** | O "dicionário" descrito acima: a camada que explica o significado dos dados |
| **Catálogo** | O conjunto de tudo o que está no dicionário |
| **Domínio** | Uma área de negócio, como vendas ou financeiro |
| **Métrica** | Um número que a empresa acompanha, com a conta que o produz |
| **Granularidade** | O que cada linha de uma tabela representa, por exemplo "um pedido" |
| **Data warehouse** | O grande armazém onde os dados da empresa ficam guardados |
| **Consulta (SQL)** | A instrução que busca números no armazém |
| **PR (pull request)** | Uma proposta de mudança que alguém precisa revisar antes de valer |
| **CI** | Verificação automática que roda a cada proposta |
| **Responsável (owner)** | Quem responde por uma área e aprova mudanças nela |

Para a visão técnica, veja [`arquitetura.md`](arquitetura.md).
