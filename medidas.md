# Medidas DAX

Tabela fato no Power BI: `v_itens_com_ads` (importada do SQLite ou do CSV exportado da visão). Dimensões: `produtos`, `canais`, `Calendario`.

```DAX
Faturamento = SUM ( v_itens_com_ads[receita] )

Pedidos = DISTINCTCOUNT ( v_itens_com_ads[pedido_id] )

Ticket Medio = DIVIDE ( [Faturamento], [Pedidos] )

Custo Produto = SUM ( v_itens_com_ads[custo_produto] )

Custos do Canal =
    SUM ( v_itens_com_ads[comissao] )
        + SUM ( v_itens_com_ads[taxa_fixa] )
        + SUM ( v_itens_com_ads[frete_rateado] )

Investimento Ads = SUM ( v_itens_com_ads[ads_rateado] )

Margem Contribuicao = [Faturamento] - [Custo Produto] - [Custos do Canal]

Margem Apos Ads = [Margem Contribuicao] - [Investimento Ads]

Margem Apos Ads % = DIVIDE ( [Margem Apos Ads], [Faturamento] )

ROAS = DIVIDE ( [Faturamento], [Investimento Ads] )

Meta Margem % = 0.10

Abaixo da Meta = IF ( [Margem Apos Ads %] < [Meta Margem %], 1, 0 )

Faturamento Mes Anterior =
    CALCULATE ( [Faturamento], DATEADD ( Calendario[Data], -1, MONTH ) )

Variacao Mensal % =
    DIVIDE ( [Faturamento] - [Faturamento Mes Anterior], [Faturamento Mes Anterior] )

-- Curva ABC
Faturamento Acumulado SKU =
VAR FatAtual = [Faturamento]
RETURN
    CALCULATE (
        [Faturamento],
        FILTER ( ALLSELECTED ( produtos[sku] ), [Faturamento] >= FatAtual )
    )

% Acumulado = DIVIDE ( [Faturamento Acumulado SKU], CALCULATE ( [Faturamento], ALLSELECTED ( produtos[sku] ) ) )

Curva ABC = SWITCH ( TRUE (), [% Acumulado] <= 0.8, "A", [% Acumulado] <= 0.95, "B", "C" )
```

Tabela calendário:

```DAX
Calendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2025, 12, 1 ), DATE ( 2026, 11, 30 ) ),
    "Ano", YEAR ( [Date] ),
    "Mes", FORMAT ( [Date], "mmm/yy" ),
    "MesNum", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
)
```
