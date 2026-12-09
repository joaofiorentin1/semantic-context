# semantic-context

Implementação de referência de uma **camada semântica como código**: um catálogo versionado e
revisado do significado de negócio (métricas, glossário, queries verificadas, produtos de dados e
artigos) que a IA lê antes de tocar no data warehouse.

Todos os nomes e dados deste repositório são fictícios (domínio `example_sales`).

## Por que catalogar dados para guiar a IA

Um LLM que recebe só o schema precisa adivinhar o significado. Nome de coluna carrega quase
nenhuma semântica, e a falha não aparece como erro: aparece como um **número plausível e errado**.

| Sem catálogo | Com catálogo |
|---|---|
| `revenue` pode ser bruta, líquida, com imposto, com estornos | `net_revenue` tem uma definição, uma expressão SQL e um responsável |
| O modelo escolhe entre 4 tabelas parecidas pelo nome | O produto de dados declara granularidade, atualização e a tabela canônica |
| Cada execução reescreve o mesmo join de um jeito | A query verificada é recuperada e reutilizada, mesmo resultado sempre |
| Regra de negócio fica na cabeça das pessoas | Artigos entram como contexto recuperado e citável |
| Ninguém sabe a quem perguntar | `owners.yaml` nomeia quem aprova cada domínio |

![Fluxo de uma pergunta, sem e com catálogo](docs/diagrams/with-vs-without.svg)

O catálogo faz quatro trabalhos técnicos:

1. **Desambiguação.** Mapeia termos em linguagem natural para uma única métrica ou entidade
   canônica (`glossary.yaml` -> `metrics/`). Remove a maior fonte de respostas erradas.
2. **Ancoragem (grounding).** A recuperação devolve definição, granularidade, filtros e ressalvas.
   O modelo monta o SQL com peças validadas em vez de inventá-las.
3. **Determinismo.** Queries verificadas (`queries/`) rodam como estão nas perguntas que cobrem.
   Mesma pergunta, mesmo SQL, mesmo número.
4. **Governança.** Tudo é arquivo no git: revisão por PR, responsável nomeado por domínio, lint no
   CI e um portão `status: proposed | approved` antes de qualquer coisa valer como autoridade. A IA
   propõe; uma pessoa aprova.

O que não vai para o git: o que a ingestão descobre sozinha (schema, linhagem, profiling) e o que
dá para derivar do código. Cure à mão só o que máquina não infere: **significado**.

## Estrutura

```
catalog/
  <dominio>/
    owners.yaml        # quem aprova mudanças neste domínio
    glossary.yaml      # termo -> métrica/entidade canônica
    metrics/*.yaml     # nome, expressão, granularidade, filtros, responsável, status
    queries/*.yaml     # SQL verificado, ligado a uma pergunta e às suas métricas
    products/*.yaml    # produto de dados: tabela, granularidade, atualização, colunas
    context/articles/  # texto curado (markdown + front matter)
  global/              # escopo da organização inteira
apps/
  validation/lint.py   # checagem de esquema e integridade referencial (portão do CI)
  skill/               # skill para o cliente de IA: source -> render/build.py -> dist/
.github/workflows/     # validação em PR
```

## Modelo de entidades

```mermaid
flowchart TD
    T["Termo do glossário<br/>glossary.yaml"] --> M["Métrica<br/>metrics/*.yaml"]
    T --> P["Produto de dados<br/>products/*.yaml"]
    M --> P
    Q["Query verificada<br/>queries/*.yaml"] --> M
    Q --> P
    A["Artigo<br/>context/articles/*.md"] -. menciona .-> T
    A -. menciona .-> M
    A -. menciona .-> P
    P --> W[("Tabela no warehouse")]
```

O linter confere toda referência: termo apontando para métrica inexistente, query com métrica não
declarada ou produto sem responsável cadastrado quebram o CI.

## Uso

```bash
pip install -r apps/validation/requirements.txt
python3 apps/validation/lint.py              # valida o catálogo
python3 apps/skill/render/build.py           # gera apps/skill/dist/
python3 apps/skill/render/build.py --check   # falha se o dist/ estiver desatualizado (CI)
```

## Adicionar um domínio

1. Copie `catalog/example_sales/` para `catalog/<dominio>/`.
2. Preencha `owners.yaml` com responsáveis reais.
3. Cadastre métricas e produtos com `status: proposed` e abra um PR.
4. Quem é responsável pelo domínio troca para `approved`. Só `approved` vale como autoridade.

```mermaid
stateDiagram-v2
    direction TB
    [*] --> proposed: PR aberto
    proposed --> proposed: lint falha ou revisão pede ajuste
    proposed --> approved: responsável aprova e faz merge
    approved --> proposed: definição muda
    approved --> [*]: item aposentado
```

![Fluxo de governança](docs/diagrams/governance-flow.svg)

## Diagramas

Os diagramas em `docs/diagrams/` saem de uma única especificação em `generate.py`, nos formatos
`.svg` (embutido neste README) e `.excalidraw` (editável: abra em https://excalidraw.com). Para
regerar: `python3 docs/diagrams/generate.py`. Os blocos Mermaid acima são renderizados pelo GitHub.

## Contrato com o cliente de IA

A skill manda o modelo, nesta ordem: resolver os termos pelo glossário, buscar a definição da
métrica e do produto, preferir uma query verificada quando houver, e só então escrever SQL novo
usando a expressão e os filtros declarados. Ele deve informar qual métrica e qual produto usou.

```mermaid
sequenceDiagram
    actor U as Pessoa
    participant C as Cliente de IA (skill)
    participant K as Catálogo
    participant W as Warehouse
    U->>C: "Qual a receita do mês?"
    C->>K: catalog.search("receita")
    K-->>C: termo receita -> metric net_revenue
    C->>K: catalog.get(net_revenue)
    K-->>C: expressão, filtros, granularidade, ressalvas, produto
    alt existe query verificada
        C->>W: executa a query verificada sem alterar
    else não existe
        C->>W: SQL novo com a expressão e os filtros declarados
    end
    W-->>C: resultado
    C-->>U: número + métrica + produto + período + ressalvas
```

## Licença

MIT
