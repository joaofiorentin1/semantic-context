# semantic-context

[![validate](https://github.com/joaofiorentin1/semantic-context/actions/workflows/validate.yml/badge.svg)](https://github.com/joaofiorentin1/semantic-context/actions/workflows/validate.yml)
![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.12-blue)

## O que é

Uma IA que responde perguntas sobre os dados de uma empresa precisa saber **o que cada palavra
significa**. "Receita" é o valor bruto ou o líquido? "Pedido" inclui carrinhos abandonados? Sem
essas respostas, ela adivinha, e quando erra não avisa: entrega um número que parece certo.

Este projeto é o **dicionário oficial** que resolve isso. Ele guarda, em arquivos de texto
versionados e revisados por pessoas:

- o **significado** de cada termo de negócio (o glossário);
- a **conta exata** por trás de cada número (as métricas);
- **qual tabela** é a fonte confiável e o que cada coluna guarda (os produtos de dados);
- **perguntas comuns** com a resposta já testada e aprovada (as consultas verificadas);
- as **regras de negócio** explicadas em texto (os artigos);
- **quem responde** por cada área e aprova mudanças (os responsáveis).

Antes de responder, a IA consulta o dicionário em vez de adivinhar, e diz qual definição usou.

> **Não é técnico?** Comece por [Entenda em 5 minutos](docs/entenda-em-5-minutos.md): explica o
> problema com um exemplo, o que muda na prática, quem faz o quê e traz um glossário.

> Todos os nomes e dados deste repositório são fictícios (domínio `example_sales`).

**Conteúdo**
[O que é](#o-que-é) ·
[Por que catalogar](#por-que-catalogar-dados-para-guiar-a-ia) ·
[Como funciona](#como-funciona) ·
[Começando](#começando) ·
[Estrutura](#estrutura) ·
[Documentação](#documentação)

---

## Por que catalogar dados para guiar a IA

*Esta seção em diante é mais técnica.*

Um LLM que recebe só o schema precisa adivinhar o significado. Nome de coluna carrega quase
nenhuma semântica, e a falha não aparece como erro: aparece como um **número plausível e errado**.

![Fluxo de uma pergunta, sem e com catálogo](docs/diagrams/with-vs-without.svg)

| Sem catálogo | Com catálogo |
|---|---|
| `revenue` pode ser bruta, líquida, com imposto, com estornos | `net_revenue` tem uma definição, uma expressão SQL e um responsável |
| O modelo escolhe entre 4 tabelas parecidas pelo nome | O produto de dados declara granularidade, atualização e a tabela canônica |
| Cada execução reescreve o mesmo join de um jeito | A query verificada é reutilizada: mesmo resultado sempre |
| Regra de negócio fica na cabeça das pessoas | Artigos entram como contexto recuperado e citável |
| Ninguém sabe a quem perguntar | `owners.yaml` nomeia quem aprova cada domínio |

O catálogo faz quatro trabalhos técnicos:

| Função | Como |
|---|---|
| **Desambiguação** | Mapeia termos em linguagem natural para uma métrica ou entidade canônica (`glossary.yaml` -> `metrics/`). Remove a maior fonte de respostas erradas. |
| **Ancoragem** | A recuperação devolve definição, granularidade, filtros e ressalvas. O modelo monta o SQL com peças validadas em vez de inventá-las. |
| **Determinismo** | Queries verificadas (`queries/`) rodam como estão nas perguntas que cobrem. Mesma pergunta, mesmo SQL, mesmo número. |
| **Governança** | Tudo é arquivo no git: revisão por PR, responsável por domínio, lint no CI e o portão `proposed` -> `approved`. A IA propõe; uma pessoa aprova. |

O que **não** vai para o git: o que a ingestão descobre sozinha (schema, linhagem, profiling) e o
que dá para derivar do código. Cure à mão só o que máquina não infere: **significado**.

## Como funciona

```mermaid
flowchart TD
    A["1. A pessoa pergunta<br/>'Qual a receita do mês?'"] --> B["2. A IA procura 'receita' no catálogo"]
    B --> C["3. O catálogo responde:<br/>receita = métrica net_revenue<br/>(receita líquida, tabela orders)"]
    C --> D{"4. Já existe uma query<br/>aprovada para essa pergunta?"}
    D -->|Sim| E["5a. A IA roda a query aprovada,<br/>sem mudar nada"]
    D -->|Não| F["5b. A IA escreve o SQL usando<br/>a conta definida no catálogo"]
    E --> G["6. O banco de dados devolve o número"]
    F --> G
    G --> H["7. A IA responde com o número<br/>e diz qual métrica, tabela e período usou"]
```

Detalhes do modelo de entidades, do contrato com o cliente e da governança em
[`docs/arquitetura.md`](docs/arquitetura.md).

## Começando

Requisitos: Python 3.12+ e `make`.

```bash
make install   # dependências, incluindo pytest
make all       # lint + testes + verificação do dist/ da skill
```

| Comando | O que faz |
|---|---|
| `make lint` | valida esquema e referências do catálogo |
| `make test` | testes do linter |
| `make build` | gera `apps/skill/dist/` |
| `make check` | falha se o `dist/` estiver desatualizado |
| `make diagrams` | regera os diagramas SVG e Excalidraw |

Para adicionar um domínio, copie `catalog/example_sales/` e siga o
[guia de contribuição](CONTRIBUTING.md).

## Estrutura

```
catalog/<dominio>/      owners, glossário, métricas, queries, produtos e artigos
catalog/global/         escopo da organização inteira
apps/validation/        linter e testes
apps/skill/             skill para o cliente de IA (source -> build -> dist)
docs/                   arquitetura e diagramas
.github/                CI, CODEOWNERS e template de PR
```

## Documentação

- [Entenda em 5 minutos](docs/entenda-em-5-minutos.md): para quem não é da área técnica
- [Arquitetura](docs/arquitetura.md): entidades, contrato, governança, skill e diagramas
- [Guia de contribuição](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## Licença

[MIT](LICENSE)
