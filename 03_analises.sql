-- Perguntas de negócio. Cada bloco responde uma pergunta.

-- P1. Como cada canal está no ano: faturamento, pedidos, ticket, margem e ROAS?
SELECT
  canal,
  ROUND(SUM(receita), 2)                                        AS faturamento,
  COUNT(DISTINCT pedido_id)                                     AS pedidos,
  ROUND(SUM(receita) / COUNT(DISTINCT pedido_id), 2)            AS ticket_medio,
  ROUND(100.0 * SUM(margem_contrib) / SUM(receita), 1)          AS margem_contrib_pct,
  ROUND(SUM(ads_rateado), 2)                                    AS ads,
  ROUND(SUM(receita) / SUM(ads_rateado), 1)                     AS roas,
  ROUND(100.0 * SUM(margem_apos_ads) / SUM(receita), 1)         AS margem_apos_ads_pct
FROM v_itens_com_ads
GROUP BY canal
ORDER BY faturamento DESC;

-- P2. Curva ABC: quais SKUs fazem 80% do faturamento?
WITH f AS (
  SELECT sku, produto, SUM(receita) AS faturamento FROM v_itens_com_ads GROUP BY sku, produto
), acum AS (
  SELECT *, SUM(faturamento) OVER (ORDER BY faturamento DESC) * 1.0 / SUM(faturamento) OVER () AS pct_acum
  FROM f
)
SELECT sku, produto, ROUND(faturamento, 2) AS faturamento, ROUND(100 * pct_acum, 1) AS pct_acumulado,
       CASE WHEN pct_acum <= 0.80 THEN 'A' WHEN pct_acum <= 0.95 THEN 'B' ELSE 'C' END AS curva
FROM acum
ORDER BY faturamento DESC;

-- P3. Onde a loja vende com prejuízo depois dos Ads (SKU x canal)?
SELECT
  sku, produto, canal,
  SUM(qtd)                                               AS unidades,
  ROUND(SUM(receita), 2)                                 AS faturamento,
  ROUND(SUM(margem_apos_ads), 2)                         AS margem_apos_ads,
  ROUND(100.0 * SUM(margem_apos_ads) / SUM(receita), 1)  AS margem_apos_ads_pct
FROM v_itens_com_ads
GROUP BY sku, produto, canal
HAVING SUM(margem_apos_ads) < 0
ORDER BY margem_apos_ads;

-- P4. Preço mínimo para 10% de margem depois dos Ads, por SKU x canal
-- preço = (custo + taxa fixa + frete por unidade) / (1 - comissão - ads% - margem alvo)
WITH base AS (
  SELECT v.sku, v.produto, v.canal,
         AVG(pr.custo_unit)                         AS custo_unit,
         MAX(c.comissao_pct)                        AS comissao_pct,
         MAX(c.taxa_fixa_item)                      AS taxa_fixa,
         SUM(v.frete_rateado) / SUM(v.qtd)          AS frete_unit,
         SUM(v.ads_rateado) / SUM(v.receita)        AS ads_pct,
         SUM(v.receita) / SUM(v.qtd)                AS preco_medio_atual
  FROM v_itens_com_ads v
  JOIN produtos pr ON pr.sku = v.sku
  JOIN canais c    ON c.canal = v.canal
  GROUP BY v.sku, v.produto, v.canal
)
SELECT sku, produto, canal,
       ROUND(preco_medio_atual, 2) AS preco_atual,
       ROUND((custo_unit + taxa_fixa + frete_unit) / (1 - comissao_pct - ads_pct - 0.10), 2) AS preco_minimo_10pct
FROM base
WHERE preco_medio_atual < (custo_unit + taxa_fixa + frete_unit) / (1 - comissao_pct - ads_pct - 0.10)
ORDER BY sku, canal;

-- P5. Evolução mensal: faturamento e margem depois dos Ads
SELECT mes,
       ROUND(SUM(receita), 2)                                AS faturamento,
       ROUND(100.0 * SUM(margem_apos_ads) / SUM(receita), 1) AS margem_apos_ads_pct
FROM v_itens_com_ads
GROUP BY mes
ORDER BY mes;
