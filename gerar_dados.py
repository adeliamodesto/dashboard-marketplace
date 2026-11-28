"""Gera a base fictícia do projeto dashboard-marketplace.
Loja fictícia: Casa Clara Utilidades (não existe). 12 meses, 5 canais.
Saída: data/*.csv e data/marketplace.db (SQLite).
"""
import csv, random, sqlite3, os
from datetime import date, timedelta

random.seed(42)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)

canais = [
    # canal, comissao, taxa_fixa_por_item, frete_medio_vendedor
    ("Mercado Livre", 0.165, 6.50, 9.0),
    ("Shopee", 0.20, 4.00, 0.0),
    ("Amazon", 0.15, 0.00, 11.0),
    ("Magalu", 0.18, 5.00, 8.0),
    ("Loja própria", 0.04, 0.00, 7.0),  # gateway de pagamento
]
canal_peso = [0.42, 0.27, 0.12, 0.09, 0.10]

categorias = {
    "Cozinha": ["Kit potes herméticos 10 pç", "Escorredor de louça inox", "Jogo de facas 6 pç", "Panela de pressão 4,5 L", "Tábua de corte bambu", "Porta-temperos giratório"],
    "Organização": ["Caixa organizadora 30 L", "Cabide veludo 50 un", "Organizador de gaveta 6 pç", "Sapateira 4 andares", "Cesto multiuso trançado"],
    "Limpeza": ["Mop giratório com balde", "Rodo mágico", "Kit escovas limpeza 5 pç", "Pano microfibra 10 un"],
    "Banheiro": ["Kit banheiro 4 pç", "Toalheiro inox", "Tapete antiderrapante", "Porta-shampoo de canto"],
    "Mesa": ["Jogo americano 6 un", "Jogo de copos 6 un", "Aparelho de jantar 20 pç", "Garrafa térmica 1 L"],
    "Iluminação": ["Fita LED 5 m", "Luminária de mesa LED", "Lâmpada LED 9 W kit 10"],
}

CUSTOS = {"Kit potes herméticos 10 pç": 38, "Escorredor de louça inox": 42, "Jogo de facas 6 pç": 55, "Panela de pressão 4,5 L": 78,
 "Tábua de corte bambu": 9, "Porta-temperos giratório": 36, "Caixa organizadora 30 L": 48, "Cabide veludo 50 un": 40,
 "Organizador de gaveta 6 pç": 22, "Sapateira 4 andares": 46, "Cesto multiuso trançado": 28, "Mop giratório com balde": 52,
 "Rodo mágico": 14, "Kit escovas limpeza 5 pç": 16, "Pano microfibra 10 un": 18, "Kit banheiro 4 pç": 30, "Toalheiro inox": 34,
 "Tapete antiderrapante": 19, "Porta-shampoo de canto": 24, "Jogo americano 6 un": 26, "Jogo de copos 6 un": 32,
 "Aparelho de jantar 20 pç": 120, "Garrafa térmica 1 L": 44, "Fita LED 5 m": 21, "Luminária de mesa LED": 39, "Lâmpada LED 9 W kit 10": 35}
produtos = []
n = 1
for cat, nomes in categorias.items():
    for nome in nomes:
        custo = round(CUSTOS[nome] * random.uniform(0.95, 1.05), 2)
        markup = random.uniform(1.7, 2.6)
        preco = round(custo * markup, 2)
        peso_venda = random.paretovariate(1.3)  # cria curva ABC realista
        produtos.append({"sku": f"CC{n:03d}", "produto": nome, "categoria": cat,
                         "custo_unit": custo, "preco_lista": preco, "_peso": peso_venda})
        n += 1

# Problemas plantados para o case (o que a análise deve encontrar):
# 1) três SKUs com preço baixo demais para Mercado Livre e Shopee (margem negativa)
for sku, preco in (("CC005", None), ("CC012", None), ("CC019", None)):
    p = next(x for x in produtos if x["sku"] == sku)
    p["preco_lista"] = round(p["custo_unit"] * 1.38, 2)
    p["_peso"] *= 2.2  # vendem muito porque estão baratos
# 2) Ads concentrado em produto de margem baixa (ver tabela ads)

ufs = ["RJ", "SP", "MG", "ES", "PR", "SC", "RS", "BA", "PE", "DF", "GO", "CE"]
uf_peso = [22, 30, 12, 3, 5, 4, 5, 5, 3, 4, 3, 4]

inicio = date(2025, 12, 1)
fim = date(2026, 11, 30)
sazonal = {12: 1.35, 1: 0.85, 2: 0.8, 3: 0.95, 4: 0.95, 5: 1.1, 6: 0.95, 7: 1.0, 8: 1.0, 9: 1.0, 10: 1.05, 11: 1.45}

pedidos, itens = [], []
pid = 100000
d = inicio
pesos_prod = [p["_peso"] for p in produtos]
while d <= fim:
    qtd_dia = int(random.gauss(30, 6) * sazonal[d.month])
    for _ in range(max(qtd_dia, 5)):
        pid += 1
        canal = random.choices([c[0] for c in canais], canal_peso)[0]
        status = random.choices(["Entregue", "Cancelado", "Devolvido"], [0.93, 0.045, 0.025])[0]
        pedidos.append({"pedido_id": pid, "data": d.isoformat(), "canal": canal,
                        "uf": random.choices(ufs, uf_peso)[0], "status": status})
        for _ in range(random.choices([1, 2, 3], [0.78, 0.17, 0.05])[0]):
            p = random.choices(produtos, pesos_prod)[0]
            desconto = random.choice([0, 0, 0, 0.05, 0.10]) if d.month in (11, 12) else random.choice([0, 0, 0.05])
            itens.append({"pedido_id": pid, "sku": p["sku"], "qtd": random.choices([1, 2, 3], [0.8, 0.15, 0.05])[0],
                          "preco_unit": round(p["preco_lista"] * (1 - desconto), 2)})
    d += timedelta(days=1)

ads = []
m = inicio
while m <= fim:
    for canal, *_ in canais:
        if canal == "Loja própria":
            base = 900
        elif canal == "Mercado Livre":
            base = 3800
        elif canal == "Shopee":
            base = 2200
        else:
            base = 1100
        inv = round(base * sazonal[m.month] * random.uniform(0.9, 1.1), 2)
        # campanha principal do mês: no ML quase sempre um dos SKUs de margem negativa
        sku_foco = random.choice(["CC005", "CC012"]) if canal in ("Mercado Livre", "Shopee") else random.choice([p["sku"] for p in produtos])
        ads.append({"mes": m.strftime("%Y-%m"), "canal": canal, "investimento": inv, "sku_foco": sku_foco})
    m = date(m.year + (m.month // 12), m.month % 12 + 1, 1)


def salvar(nome, linhas, campos):
    with open(os.path.join(OUT, nome), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for l in linhas:
            w.writerow({k: l[k] for k in campos})

salvar("produtos.csv", produtos, ["sku", "produto", "categoria", "custo_unit", "preco_lista"])
salvar("canais.csv", [{"canal": c[0], "comissao_pct": c[1], "taxa_fixa_item": c[2], "frete_medio_pedido": c[3]} for c in canais],
       ["canal", "comissao_pct", "taxa_fixa_item", "frete_medio_pedido"])
salvar("pedidos.csv", pedidos, ["pedido_id", "data", "canal", "uf", "status"])
salvar("itens_pedido.csv", itens, ["pedido_id", "sku", "qtd", "preco_unit"])
salvar("ads.csv", ads, ["mes", "canal", "investimento", "sku_foco"])

db = os.path.join(OUT, "marketplace.db")
if os.path.exists(db):
    os.remove(db)
con = sqlite3.connect(db)
con.executescript(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sql", "01_schema.sql"), encoding="utf-8").read())
for tabela, arq in (("produtos", "produtos.csv"), ("canais", "canais.csv"), ("pedidos", "pedidos.csv"),
                    ("itens_pedido", "itens_pedido.csv"), ("ads", "ads.csv")):
    with open(os.path.join(OUT, arq), encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    cols = list(r[0].keys())
    con.executemany(f"INSERT INTO {tabela} ({','.join(cols)}) VALUES ({','.join('?'*len(cols))})",
                    [tuple(x[c] for c in cols) for x in r])
con.commit()
print(len(produtos), "produtos |", len(pedidos), "pedidos |", len(itens), "itens |", len(ads), "linhas de ads")
