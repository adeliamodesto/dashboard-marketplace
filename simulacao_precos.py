"""Simula o efeito de reprecificar os SKUs x canal que vendem abaixo do preço mínimo.

Premissas (ajuste aqui):
- MARGEM_ALVO: margem depois dos Ads usada no preço mínimo
- ELASTICIDADE: cada 1% de aumento de preço derruba ELASTICIDADE% das unidades
- LIMITE_AUMENTO: acima disso não se reprecifica; o item sai do canal (ou vira kit)
  e a fatia de Ads dele deixa de ser gasta
- Nos itens reprecificados, o Ads em reais fica igual (cenário conservador)
Saída: outputs/simulacao_resumo.csv e outputs/simulacao_por_sku_canal.csv
"""
import os, sqlite3, csv

MARGEM_ALVO = 0.10
ELASTICIDADE = 1.2
LIMITE_AUMENTO = 0.30

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, "data", "marketplace.db"))
con.executescript(open(os.path.join(BASE, "sql", "02_views.sql"), encoding="utf-8").read())
os.makedirs(os.path.join(BASE, "outputs"), exist_ok=True)

linhas = con.execute("""
SELECT v.sku, v.produto, v.canal, SUM(v.qtd), SUM(v.receita), SUM(v.custo_produto), SUM(v.taxa_fixa),
       SUM(v.frete_rateado), SUM(v.ads_rateado), MAX(c.comissao_pct)
FROM v_itens_com_ads v JOIN canais c ON c.canal = v.canal
GROUP BY v.sku, v.produto, v.canal""").fetchall()

ads_total = sum(l[8] for l in linhas)
antes = {"receita": 0, "margem": 0}
depois = {"receita": 0, "margem": 0}
detalhe = []
for sku, prod, canal, un, rec, custo, taxa, frete, ads, com in linhas:
    margem = rec - custo - rec * com - taxa - frete - ads
    antes["receita"] += rec
    antes["margem"] += margem
    preco_atual = rec / un
    ads_pct = ads / rec
    preco_min = (custo / un + taxa / un + frete / un) / (1 - com - ads_pct - MARGEM_ALVO)
    if preco_atual < preco_min:
        aumento = preco_min / preco_atual - 1
        if aumento > LIMITE_AUMENTO:
            acao, un2, rec2, margem2 = "Retirar do canal ou montar kit", 0, 0.0, 0.0
        else:
            acao = "Reprecificar"
            un2 = un * max(0.0, 1 - ELASTICIDADE * aumento)
            rec2 = un2 * preco_min
            margem2 = rec2 - custo / un * un2 - rec2 * com - taxa / un * un2 - frete / un * un2 - ads
        detalhe.append([sku, prod, canal, acao, round(preco_atual, 2), round(preco_min, 2), un, round(un2),
                        round(margem, 2), round(margem2, 2)])
    else:
        rec2, margem2 = rec, margem
    depois["receita"] += rec2
    depois["margem"] += margem2

with open(os.path.join(BASE, "outputs", "simulacao_por_sku_canal.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sku", "produto", "canal", "acao", "preco_atual", "preco_minimo", "unidades_antes", "unidades_depois",
                "margem_antes", "margem_depois"])
    w.writerows(sorted(detalhe, key=lambda x: x[8]))

resumo = [
    ["indicador", "antes", "depois"],
    ["faturamento", round(antes["receita"], 2), round(depois["receita"], 2)],
    ["margem_apos_ads_reais", round(antes["margem"], 2), round(depois["margem"], 2)],
    ["margem_apos_ads_pct", round(100 * antes["margem"] / antes["receita"], 1), round(100 * depois["margem"] / depois["receita"], 1)],
    ["combinacoes_reprecificadas", "", sum(1 for d in detalhe if d[3] == "Reprecificar")],
    ["combinacoes_retiradas_ou_kit", "", sum(1 for d in detalhe if d[3] != "Reprecificar")],
]
with open(os.path.join(BASE, "outputs", "simulacao_resumo.csv"), "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(resumo)
for r in resumo:
    print(r)
