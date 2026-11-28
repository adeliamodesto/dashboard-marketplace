# Roteiro do painel no Power BI

Cada etapa corresponde a um domínio da prova PL-300.

## 1. Preparar os dados (Power Query)

- Obter dados: Texto/CSV, arquivo `outputs/base_itens.csv`, e os CSVs `data/produtos.csv` e `data/canais.csv`.
- Conferir tipos: `data` como Data, valores como Número decimal, `pedido_id` como Número inteiro.
- Criar a tabela `Calendario` (ver [dax/medidas.md](../dax/medidas.md)) e marcá-la como tabela de datas.

## 2. Modelar

- Relacionamentos 1:N: `produtos[sku]` → `base_itens[sku]`, `canais[canal]` → `base_itens[canal]`, `Calendario[Date]` → `base_itens[data]`.
- Direção de filtro simples. Ocultar as colunas de chave na tabela fato.
- Criar as medidas de [dax/medidas.md](../dax/medidas.md) numa tabela `_Medidas`.

## 3. Visualizar (3 páginas)

| Página | Visuais |
|---|---|
| Visão geral | Cartões: Faturamento, Margem Apos Ads %, ROAS, Pedidos. Barras: Margem Apos Ads % por canal, com linha de meta. Linha: faturamento e margem por mês |
| Produtos | Pareto da curva ABC. Matriz SKU x canal com Margem Apos Ads %, com formatação condicional em vermelho abaixo de 10% |
| Plano de ação | Tabela importada de `outputs/simulacao_por_sku_canal.csv`, com segmentação por ação (Reprecificar, Retirar ou kit) |

## 4. Publicar

- Salvar o `.pbix` na pasta `powerbi/`.
- Exportar cada página como imagem para a pasta `img/` e incluir no README.
- Se tiver acesso ao Power BI Service, publicar com "Publicar na Web" só com dados fictícios, como estes.
