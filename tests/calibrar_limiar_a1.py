"""Calibra offline o limiar de risco do A1, sem chamar a API.

Usa pedidos históricos que estavam em trânsito no P75 da rota (o mesmo recorte da bateria),
excluindo os 54 pedidos da bateria. Separa 70% para escolher o limiar e 30% para validar.
O sinal é `dias_ate_prometido` (folga até o prazo prometido), o mesmo que a tool
`calcular_sinais_atraso` devolve.

Uso: python tests/calibrar_limiar_a1.py --dados <pasta_csvs>
Saída: tabela no stdout e tests/calibracao_a1.json
"""
import argparse, json, sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "prototypes" / "tools"))
from olist_tools import Dados  # noqa: E402

META_ALARME = 0.30   # alarme falso máximo aceito para risco MEDIO ou ALTO
META_ALARME_ALTO = 0.05


def recorte(d: Dados):
    o = d.pedidos.dropna(subset=["order_delivered_customer_date", "order_delivered_carrier_date",
                                 "order_estimated_delivery_date", "seller_state"]).reset_index()
    o = o.merge(d.rotas[[0.75]].rename(columns={0.75: "p75"}),
                left_on=["seller_state", "customer_state"], right_index=True)
    o["hoje"] = o.order_purchase_timestamp + pd.to_timedelta(o.p75.round(), unit="D")
    o = o[(o.order_delivered_carrier_date <= o.hoje) & (o.order_delivered_customer_date > o.hoje)].copy()
    o["atrasou"] = o.order_delivered_customer_date > o.order_estimated_delivery_date
    o["dias_ate_prometido"] = (o.order_estimated_delivery_date.dt.normalize() - o.hoje).dt.days
    teste = {json.loads(l)["order_id"] for l in open(RAIZ / "tests" / "casos_a1.jsonl", encoding="utf-8")}
    return o[~o.order_id.isin(teste)]


def taxas(df, t):
    s = df.dias_ate_prometido <= t
    return float(s[df.atrasou].mean()), float(s[~df.atrasou].mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", required=True)
    a = ap.parse_args()
    o = recorte(Dados(a.dados))
    treino = o.sample(frac=0.7, random_state=7)
    valid = o.drop(treino.index)
    grade = []
    print("limiar  recall  alarme_falso   (treino)")
    for t in range(-2, 16):
        r, f = taxas(treino, t)
        grade.append({"limiar_dias": t, "recall": round(r, 3), "alarme_falso": round(f, 3)})
        print(f"{t:>6}  {r:6.2f}  {f:12.2f}")
    medio = max(g["limiar_dias"] for g in grade if g["alarme_falso"] <= META_ALARME)
    alto = max(g["limiar_dias"] for g in grade if g["alarme_falso"] <= META_ALARME_ALTO)
    rv, fv = taxas(valid, medio)
    ra, fa = taxas(valid, alto)
    res = {"sinal": "dias_ate_prometido", "pedidos_treino": len(treino), "pedidos_validacao": len(valid),
           "atrasos_validacao": int(valid.atrasou.sum()),
           "limiar_medio_dias": medio, "limiar_alto_dias": alto,
           "validacao_medio_ou_alto": {"recall": round(rv, 3), "alarme_falso": round(fv, 3)},
           "validacao_alto": {"recall": round(ra, 3), "alarme_falso": round(fa, 3)},
           "grade_treino": grade}
    print(json.dumps({k: v for k, v in res.items() if k != "grade_treino"}, ensure_ascii=False, indent=1))
    (RAIZ / "tests" / "calibracao_a1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                                       encoding="utf-8")


if __name__ == "__main__":
    main()
