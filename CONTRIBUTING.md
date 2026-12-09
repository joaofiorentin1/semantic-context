# Contribuindo

## Fluxo

1. Crie um branch a partir de `main`.
2. Altere o catálogo seguindo o modelo em [`docs/arquitetura.md`](docs/arquitetura.md).
3. Rode `make all` localmente.
4. Abra um PR. O CI roda o mesmo `make all`.
5. Quem é responsável pelo domínio (`owners.yaml`) revisa e troca `proposed` por `approved`.

## Regras do catálogo

| Regra | Motivo |
|---|---|
| Todo domínio tem `owners.yaml` não vazio | alguém responde por cada definição |
| O campo `name` é igual ao nome do arquivo | a referência cruzada é por nome |
| Métrica aponta para um produto existente | a expressão só faz sentido sobre uma tabela conhecida |
| Query verificada declara as métricas que usa | permite rastrear o impacto de uma mudança |
| Só `approved` vale como autoridade | a IA propõe, a pessoa aprova |
| Identificadores (chaves, colunas, métricas) em inglês, `snake_case` | consistência entre domínios |
| Texto descritivo em português | quem lê o catálogo é a equipe de negócio |

## Commits

[Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `chore:`,
com escopo opcional (`feat(example_sales): ...`).

## Ambiente

```bash
make install   # dependências, incluindo pytest
make all       # lint + testes + verificação do dist/
```
