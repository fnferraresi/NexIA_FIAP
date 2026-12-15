"""Gera base_conhecimento/K7_indicadores_categoria.json a partir dos CSVs da Olist.

Uso: python prototypes/a3-low-code/gerar_k7_indicadores.py --dados dados/

Número se calcula, não se recupera: esta tabela é entregue ao agente por um nó de código
(n8n e Dify), não por busca semântica.
"""
import argparse, json
from pathlib import Path
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--dados", default="dados")
ap.add_argument("--saida", default="base_conhecimento/K7_indicadores_categoria.json")
ap.add_argument("--min-avaliacoes", type=int, default=300)
a = ap.parse_args()
d = Path(a.dados)

rev = pd.read_csv(d / "olist_order_reviews_dataset.csv").drop_duplicates("review_id")
ords = pd.read_csv(d / "olist_orders_dataset.csv",
                   parse_dates=["order_delivered_customer_date", "order_estimated_delivery_date"])
items = pd.read_csv(d / "olist_order_items_dataset.csv")
prods = pd.read_csv(d / "olist_products_dataset.csv")

# categoria do pedido = categoria do primeiro item
cat = (items.sort_values("order_item_id").drop_duplicates("order_id")
       .merge(prods[["product_id", "product_category_name"]], on="product_id", how="left")
       [["order_id", "product_category_name"]])
ords["atrasado"] = ords.order_delivered_customer_date > ords.order_estimated_delivery_date
df = rev.merge(ords[["order_id", "atrasado"]], on="order_id", how="left").merge(cat, on="order_id", how="left")
df["categoria"] = df.product_category_name.fillna("sem_categoria")
df["tem_comentario"] = df.review_comment_message.fillna("").str.strip() != ""
df["negativa"] = df.review_score <= 2

def resumo(g):
    atr = g[g.atrasado == True]
    return {
        "avaliacoes": int(len(g)),
        "nota_media": round(float(g.review_score.mean()), 2),
        "pct_nota_1_2": round(100 * float(g.negativa.mean()), 1),
        "pct_com_comentario": round(100 * float(g.tem_comentario.mean()), 1),
        "pct_pedidos_atrasados": round(100 * float((g.atrasado == True).mean()), 1),
        "nota_media_atrasados": round(float(atr.review_score.mean()), 2) if len(atr) else None,
    }

geral = resumo(df)
por_cat = {c: resumo(g) for c, g in df.groupby("categoria") if len(g) >= a.min_avaliacoes}
por_cat = dict(sorted(por_cat.items(), key=lambda kv: -kv[1]["pct_nota_1_2"]))
out = {
    "fonte": "Olist Brazilian E-Commerce (espelho com 100.000 avaliações; ver dados/SHA256SUMS)",
    "periodo": f"{rev.review_creation_date.min()[:10]} a {rev.review_creation_date.max()[:10]}",
    "regra": f"categorias com pelo menos {a.min_avaliacoes} avaliações; categoria do pedido = do primeiro item; review_id deduplicado",
    "geral": geral,
    "por_categoria": por_cat,
}
Path(a.saida).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(por_cat)} categorias; geral: {geral}")
