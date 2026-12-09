---
title: Política de estorno e seu efeito nas métricas de vendas
domain: example_sales
mentions:
  terms: [receita]
  metrics: [net_revenue]
  products: [orders]
status: approved
---

O estorno é permitido por 30 dias após a entrega. Cada estorno atualiza `refunded_amount` na
linha do pedido original, então a `net_revenue` de um mês passado pode diminuir depois que o mês
fecha. Relatórios mensais devem informar a data de extração.
