# Arquitetura

## Visão geral

```mermaid
flowchart TD
    subgraph Git["Repositório (fonte da verdade)"]
        C["catalog/<dominio>/"]
        S["apps/skill/source"]
    end
    C --> L["lint.py<br/>valida esquema e referências"]
    S --> B["build.py<br/>resolve capacidades em tools"]
    L --> CI{"CI"}
    B --> CI
    CI -->|aprovado| M["merge em main"]
    M --> D["apps/skill/dist/"]
    D --> AI["Cliente de IA"]
    AI --> K["Consulta o catálogo<br/>só itens approved"]
```

## Estrutura de pastas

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
  validation/          # lint.py, testes e dependências
  skill/               # source/, capabilities.yaml, render/build.py, dist/
docs/
  arquitetura.md       # este documento
  diagrams/            # .excalidraw e .svg gerados por generate.py
.github/               # CI, CODEOWNERS e template de PR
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

| Entidade | Campos obrigatórios | Para que serve |
|---|---|---|
| Termo | `term`, `definition` e `metric` ou `product` | traduz a linguagem do negócio para uma entidade canônica |
| Métrica | `name`, `description`, `expression`, `product`, `grain`, `owner`, `status` | uma definição, uma expressão SQL, um responsável |
| Produto | `name`, `description`, `table`, `grain`, `owner`, `columns`, `status` | declara a tabela canônica, a granularidade e as colunas |
| Query verificada | `name`, `question`, `metrics`, `product`, `sql`, `status` | resposta determinística para uma pergunta conhecida |
| Artigo | front matter com `title`, `domain`, `mentions`, `status` | contexto em prosa, recuperável e citável |

O linter confere toda referência. Termo apontando para métrica inexistente, query com métrica não
declarada ou responsável fora de `owners.yaml` quebram o CI.

## Contrato com o cliente de IA

A skill manda o modelo, nesta ordem: resolver os termos pelo glossário, buscar a definição da
métrica e do produto, preferir uma query verificada quando houver, e só então escrever SQL novo
usando a expressão e os filtros declarados. Ele informa qual métrica e qual produto usou.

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

## Governança

```mermaid
stateDiagram-v2
    direction TB
    [*] --> proposed: PR aberto
    proposed --> proposed: lint falha ou revisão pede ajuste
    proposed --> approved: responsável aprova e faz merge
    approved --> proposed: definição muda
    approved --> [*]: item aposentado
```

![Fluxo de governança](diagrams/governance-flow.svg)

## Adicionar um domínio

1. Copie `catalog/example_sales/` para `catalog/<dominio>/`.
2. Preencha `owners.yaml` com responsáveis reais.
3. Cadastre métricas e produtos com `status: proposed` e abra um PR.
4. Quem é responsável pelo domínio troca para `approved`.

## Skill

`apps/skill/source/SKILL.md` usa placeholders `{{cap:capacidade}}`. O `capabilities.yaml` resolve
cada capacidade para o nome real da tool no servidor MCP do cliente. O `build.py` gera
`apps/skill/dist/`, que fica commitado para a mudança aparecer no diff do PR. O `build.py --check`
falha o CI se o `dist/` estiver desatualizado.

## Diagramas

`docs/diagrams/generate.py` gera `.svg` (embutido na documentação) e `.excalidraw` (editável em
https://excalidraw.com) a partir da mesma especificação. O CI falha se os arquivos commitados
divergirem do gerador.
