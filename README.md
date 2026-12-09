# semantic-context

[![validate](https://github.com/joaofiorentin1/semantic-context/actions/workflows/validate.yml/badge.svg)](https://github.com/joaofiorentin1/semantic-context/actions/workflows/validate.yml)
![license](https://img.shields.io/badge/license-MIT-blue)
![python](https://img.shields.io/badge/python-3.12-blue)

Camada semântica **como código**: um catálogo versionado e revisado do significado de negócio
(métricas, glossário, queries verificadas, produtos de dados e artigos) que a IA lê antes de tocar
no data warehouse.

> Todos os nomes e dados deste repositório são fictícios (domínio `example_sales`).

**Conteúdo**
[Por que catalogar](#por-que-catalogar-dados-para-guiar-a-ia) ·
[Como funciona](#como-funciona) ·
[Começando](#começando) ·
[Estrutura](#estrutura) ·
[Documentação](#documentação)

---

## Por que catalogar dados para guiar a IA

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
sequenceDiagram
    actor U as Pessoa
    participant C as Cliente de IA (skill)
    participant K as Catálogo
    participant W as Warehouse
    U->>C: "Qual a receita do mês?"
    C->>K: busca o termo "receita"
    K-->>C: métrica net_revenue + produto orders
    alt existe query verificada
        C->>W: executa a query sem alterar
    else não existe
        C->>W: SQL novo com a expressão declarada
    end
    W-->>C: resultado
    C-->>U: número + métrica + produto + período + ressalvas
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

- [Arquitetura](docs/arquitetura.md): entidades, contrato, governança, skill e diagramas
- [Guia de contribuição](CONTRIBUTING.md)
- [Changelog](CHANGELOG.md)

## Licença

[MIT](LICENSE)
