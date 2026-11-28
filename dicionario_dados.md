# Dicionário de dados

| Tabela | Coluna | Descrição |
|---|---|---|
| produtos | sku, produto, categoria | Cadastro do produto |
| produtos | custo_unit | Custo de compra por unidade (R$) |
| produtos | preco_lista | Preço de tabela (R$) |
| canais | comissao_pct | Comissão do canal sobre a venda |
| canais | taxa_fixa_item | Taxa fixa cobrada por unidade vendida (R$) |
| canais | frete_medio_pedido | Frete pago pela loja por pedido (R$) |
| pedidos | pedido_id, data, canal, uf | Cabeçalho do pedido |
| pedidos | status | Entregue, Cancelado ou Devolvido. Só Entregue entra no resultado |
| itens_pedido | qtd, preco_unit | Quantidade e preço praticado, já com desconto |
| ads | mes, canal, investimento | Investimento mensal em anúncios por canal (R$) |
| ads | sku_foco | Produto que recebeu a maior parte do investimento no mês |

Regras de cálculo (visão `v_itens_com_ads`):

- Frete do pedido rateado entre os itens pela participação na receita do pedido.
- Ads do mês rateado entre os itens do canal pela participação na receita do canal no mês.
- Margem de contribuição = receita - custo do produto - comissão - taxa fixa - frete.
- Margem depois dos Ads = margem de contribuição - Ads rateado.
