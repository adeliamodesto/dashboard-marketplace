# Margem por canal em marketplace: onde a loja vende e não ganha

Projeto de análise de dados com **SQL, Python, Excel e Power BI** sobre a operação multicanal de uma loja fictícia de utilidades domésticas (Casa Clara Utilidades). Os dados são gerados por script e não pertencem a nenhuma empresa real. A lógica de custos (comissão, taxa fixa por item, frete do vendedor e Ads) segue a forma como os marketplaces cobram no Brasil.

![Margem por canal](margem_por_canal.png)

## Problema

A loja vende em cinco canais (Mercado Livre, Shopee, Amazon, Magalu e loja própria) e acompanha só o faturamento. Em 12 meses foram R$ 1,1 milhão faturados, mas a margem depois dos Ads ficou em **9,7%**, abaixo da meta de 10%. A pergunta da diretoria: **em quais produtos e canais a loja vende e perde dinheiro, e o que fazer com cada um?**

## O que fiz

1. **Modelagem dos dados** em estrela no SQLite: pedidos, itens, produtos, canais e Ads ([sql/01_schema.sql](01_schema.sql)).
2. **Cálculo da margem por item** com comissão, taxa fixa, frete rateado pelo valor do item e Ads rateado pela receita do canal no mês ([sql/02_views.sql](02_views.sql)).
3. **Cinco perguntas de negócio em SQL** ([sql/03_analises.sql](03_analises.sql)): resultado por canal, curva ABC, SKUs com prejuízo, preço mínimo para 10% de margem e evolução mensal.
4. **Simulação em Python** de reprecificação com elasticidade de preço e regra de saída do canal ([python/simulacao_precos.py](simulacao_precos.py)).
5. **Planilha em Excel** com resumo por canal em fórmulas (SOMASES) sobre a base ([outputs/analise_marketplace.xlsx](analise_marketplace.xlsx)).
6. **Painel no Power BI** com as medidas DAX documentadas ([dax/medidas.md](medidas.md)).

## O que a análise encontrou

| Achado | Número |
|---|---|
| O Mercado Livre é o maior canal, mas tem a menor margem depois dos Ads, junto com a Magalu | 42% do faturamento, 3,8% de margem |
| A loja própria tem a maior margem | 27,9% |
| A taxa fixa por item torna inviáveis os produtos baratos no Mercado Livre | Tábua de corte: -98,7% de margem |
| O Ads do Mercado Livre e da Shopee está concentrado em produtos que dão prejuízo | Mop giratório e tábua de corte |
| 13 dos 26 SKUs fazem 80% do faturamento | Curva A |

![Curva ABC](curva_abc.png)

## Resultado (simulação)

Regra aplicada: nenhum SKU abaixo de 10% de margem depois dos Ads em nenhum canal.

| Ação | Combinações SKU x canal |
|---|---|
| Reprecificar (aumento de até 30%) | 48 |
| Retirar do canal ou vender em kit (aumento necessário acima de 30%) | 23 |

| Indicador | Antes | Depois |
|---|---|---|
| Faturamento | R$ 1,11 milhão | R$ 0,89 milhão |
| Margem depois dos Ads | R$ 107 mil (9,7%) | R$ 163 mil (18,4%) |

**A loja abriria mão de 20% do faturamento que dava prejuízo para ganhar 52% a mais de margem em reais.** As premissas (elasticidade de 1,2 e limite de 30% de aumento) ficam no topo do script e podem ser ajustadas.

![Simulação antes e depois](simulacao_antes_depois.png)

## Como rodar

```bash
python gerar_dados.py         # gera os CSVs e marketplace.db
python simulacao_precos.py    # gera simulacao_*.csv
```

As consultas de `03_analises.sql` rodam em qualquer cliente SQLite (DB Browser for SQLite, DBeaver) depois de executar `02_views.sql`.

## Arquivos

| Tipo | Arquivos |
|---|---|
| Dados fictícios | produtos.csv, canais.csv, pedidos.csv, itens_pedido.csv, ads.csv, marketplace.db |
| SQL | 01_schema.sql, 02_views.sql, 03_analises.sql |
| Python | gerar_dados.py, simulacao_precos.py |
| Power BI | medidas.md, roteiro_power_bi.md |
| Resultados | analise_marketplace.xlsx, base_itens.csv, simulacao_resumo.csv, simulacao_por_sku_canal.csv |
| Documentação | dicionario_dados.md |
| Gráficos | margem_por_canal.png, curva_abc.png, simulacao_antes_depois.png |

## Autora

Adélia Modesto, Analista de Sistemas e Negócios. [LinkedIn](https://www.linkedin.com/in/adeliamodesto) · [Habilidades](https://adeliamodesto.github.io/habilidades/)
