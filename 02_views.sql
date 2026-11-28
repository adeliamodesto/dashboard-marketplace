-- Visões de apoio. Só pedidos entregues entram no resultado.

-- 1) Cada linha de item com receita, custos do canal e margem de contribuição
DROP VIEW IF EXISTS v_itens_resultado;
CREATE VIEW v_itens_resultado AS
WITH receita_pedido AS (
  SELECT i.pedido_id, SUM(i.qtd * i.preco_unit) AS receita_pedido
  FROM itens_pedido i GROUP BY i.pedido_id
)
SELECT
  p.pedido_id,
  p.data,
  substr(p.data, 1, 7)                              AS mes,
  p.canal,
  p.uf,
  i.sku,
  pr.produto,
  pr.categoria,
  i.qtd,
  i.qtd * i.preco_unit                              AS receita,
  i.qtd * pr.custo_unit                             AS custo_produto,
  i.qtd * i.preco_unit * c.comissao_pct             AS comissao,
  i.qtd * c.taxa_fixa_item                          AS taxa_fixa,
  -- frete do pedido rateado pela participação do item na receita do pedido
  c.frete_medio_pedido * (i.qtd * i.preco_unit) / rp.receita_pedido AS frete_rateado
FROM itens_pedido i
JOIN pedidos  p  ON p.pedido_id = i.pedido_id
JOIN produtos pr ON pr.sku = i.sku
JOIN canais   c  ON c.canal = p.canal
JOIN receita_pedido rp ON rp.pedido_id = i.pedido_id
WHERE p.status = 'Entregue';

-- 2) Ads do mês rateado pelos itens do canal, proporcional à receita
DROP VIEW IF EXISTS v_itens_com_ads;
CREATE VIEW v_itens_com_ads AS
WITH receita_canal_mes AS (
  SELECT mes, canal, SUM(receita) AS receita_cm FROM v_itens_resultado GROUP BY mes, canal
)
SELECT
  v.*,
  a.investimento * v.receita / r.receita_cm                                   AS ads_rateado,
  v.receita - v.custo_produto - v.comissao - v.taxa_fixa - v.frete_rateado    AS margem_contrib,
  v.receita - v.custo_produto - v.comissao - v.taxa_fixa - v.frete_rateado
    - a.investimento * v.receita / r.receita_cm                               AS margem_apos_ads
FROM v_itens_resultado v
JOIN receita_canal_mes r ON r.mes = v.mes AND r.canal = v.canal
JOIN ads a              ON a.mes = v.mes AND a.canal = v.canal;
