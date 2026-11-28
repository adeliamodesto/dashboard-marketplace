-- Modelo de dados (estrela): fatos = itens_pedido e ads; dimensões = produtos, canais, pedidos
CREATE TABLE produtos (
  sku          TEXT PRIMARY KEY,
  produto      TEXT NOT NULL,
  categoria    TEXT NOT NULL,
  custo_unit   REAL NOT NULL,
  preco_lista  REAL NOT NULL
);

CREATE TABLE canais (
  canal              TEXT PRIMARY KEY,
  comissao_pct       REAL NOT NULL,  -- comissão do marketplace sobre a venda
  taxa_fixa_item     REAL NOT NULL,  -- taxa fixa por unidade vendida
  frete_medio_pedido REAL NOT NULL   -- frete pago pelo vendedor, por pedido
);

CREATE TABLE pedidos (
  pedido_id INTEGER PRIMARY KEY,
  data      TEXT NOT NULL,
  canal     TEXT NOT NULL REFERENCES canais(canal),
  uf        TEXT NOT NULL,
  status    TEXT NOT NULL            -- Entregue, Cancelado, Devolvido
);

CREATE TABLE itens_pedido (
  pedido_id  INTEGER NOT NULL REFERENCES pedidos(pedido_id),
  sku        TEXT NOT NULL REFERENCES produtos(sku),
  qtd        INTEGER NOT NULL,
  preco_unit REAL NOT NULL
);

CREATE TABLE ads (
  mes          TEXT NOT NULL,        -- AAAA-MM
  canal        TEXT NOT NULL REFERENCES canais(canal),
  investimento REAL NOT NULL,
  sku_foco     TEXT REFERENCES produtos(sku)
);

CREATE INDEX ix_itens_pedido ON itens_pedido(pedido_id);
CREATE INDEX ix_pedidos_canal ON pedidos(canal, data);
