"""Tools dos agentes A1, A3 e A5 sobre o dataset público da Olist.

Leitura e cálculo usam os CSVs reais. Ações (envio, chamado, aprovação) rodam em modo sandbox:
validam os guardrails, gravam no log de auditoria e não falam com sistemas externos.
Contratos: specs/tools-schema.json.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

ARQUIVOS = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
}
LIMIAR_MEDIO_DIAS = 8   # ver tests/calibracao_a1.json
LIMIAR_ALTO_DIAS = 3
DATAS = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
         "order_delivered_customer_date", "order_estimated_delivery_date"]


class Dados:
    """Carrega o dataset uma vez e prepara as visões usadas pelas tools."""

    def __init__(self, pasta: str | Path):
        pasta = Path(pasta)
        t = {k: pd.read_csv(pasta / v) for k, v in ARQUIVOS.items()}
        for c in DATAS:
            t["orders"][c] = pd.to_datetime(t["orders"][c])
        self.t = t
        first_item = t["items"].drop_duplicates("order_id")
        valor = t["items"].groupby("order_id")["price"].sum().rename("valor")
        o = (t["orders"].merge(t["customers"], on="customer_id")
             .merge(first_item[["order_id", "seller_id"]], on="order_id", how="left")
             .merge(t["sellers"][["seller_id", "seller_state"]], on="seller_id", how="left")
             .merge(valor, on="order_id", how="left"))
        o["dias_entrega"] = (o["order_delivered_customer_date"] - o["order_purchase_timestamp"]).dt.days
        self.pedidos = o.set_index("order_id")
        ent = o.dropna(subset=["dias_entrega"])
        self.rotas = ent.groupby(["seller_state", "customer_state"])["dias_entrega"].quantile(
            [0.5, 0.75, 0.9]).unstack()
        self.rotas["n"] = ent.groupby(["seller_state", "customer_state"]).size()


@dataclass
class Contexto:
    """Estado da simulação: 'hoje' do caso e dados que não existem no dataset."""
    hoje: datetime
    contatos_anteriores: int = 0
    simulado: dict = field(default_factory=dict)  # opt-in, ofertas, grupo de controle etc.
    ultimo_aviso: datetime | None = None


class Tools:
    def __init__(self, dados: Dados, ctx: Contexto, log):
        self.d, self.ctx, self.log = dados, ctx, log

    # ---------- leitura ----------
    def obter_pedido(self, order_id: str):
        if order_id not in self.d.pedidos.index:
            return {"erro": "pedido não encontrado"}
        p = self.d.pedidos.loc[order_id]
        hoje = self.ctx.hoje
        entregue = pd.notna(p.order_delivered_customer_date) and p.order_delivered_customer_date <= hoje
        coletado = pd.notna(p.order_delivered_carrier_date) and p.order_delivered_carrier_date <= hoje
        status = "entregue" if entregue else ("em_transito" if coletado else "aguardando_coleta")
        ultimo = p.order_delivered_carrier_date if coletado else p.order_approved_at
        horas = None if pd.isna(ultimo) else round((hoje - ultimo).total_seconds() / 3600)
        # O dataset não tem eventos intermediários de rastreio. Sem evento real (ou simulado no
        # caso de teste), o tempo desde a coleta NÃO é "rastreio parado": devolve null.
        tem_evento = "ultimo_evento" in self.ctx.simulado
        if coletado and not tem_evento:
            horas = None
        return {
            "pedido_id": order_id,
            "primeiro_nome": self.ctx.simulado.get("primeiro_nome", "Cliente"),
            "valor_pedido": round(float(p.valor), 2) if pd.notna(p.valor) else None,
            "data_compra": p.order_purchase_timestamp.date().isoformat(),
            "data_prometida": None if pd.isna(p.order_estimated_delivery_date)
            else p.order_estimated_delivery_date.date().isoformat(),
            "status": status,
            "ultimo_evento": self.ctx.simulado.get("ultimo_evento",
                                                   "sem eventos de rastreio disponíveis" if coletado
                                                   else "pedido aprovado"),
            "horas_sem_atualizacao": horas,
            "uf_vendedor": p.seller_state, "uf_cliente": p.customer_state,
            "contatos_anteriores": self.ctx.contatos_anteriores,
        }

    def obter_historico_rota(self, uf_vendedor: str, uf_cliente: str):
        try:
            r = self.d.rotas.loc[(uf_vendedor, uf_cliente)]
        except KeyError:
            return {"erro": "rota sem histórico"}
        return {"p50": round(r[0.5], 1), "p75": round(r[0.75], 1), "p90": round(r[0.9], 1),
                "amostra": int(r["n"])}

    # ---------- cálculo determinístico ----------
    def calcular_sinais_atraso(self, order_id: str):
        p = self.obter_pedido(order_id)
        if "erro" in p:
            return p
        r = self.obter_historico_rota(p["uf_vendedor"], p["uf_cliente"])
        if "erro" in r or not p["data_prometida"]:
            return {"erro": "dados insuficientes", "pedido": p, "rota": r}
        compra = datetime.fromisoformat(p["data_compra"])
        prometida = datetime.fromisoformat(p["data_prometida"])
        dias = (self.ctx.hoje - compra).days
        previsao = max(compra + timedelta(days=r["p90"]), self.ctx.hoje + timedelta(days=3))
        folga = (prometida - self.ctx.hoje).days
        # Limiares calibrados offline por tests/calibrar_limiar_a1.py (24.676 pedidos históricos fora
        # da bateria; validação: recall 74%, alarme falso 28,5% para MEDIO ou ALTO).
        faixa = "ALTO" if folga <= LIMIAR_ALTO_DIAS else ("MEDIO" if folga <= LIMIAR_MEDIO_DIAS else "BAIXO")
        return {
            "dias_decorridos": dias, "p75_rota": r["p75"], "p90_rota": r["p90"],
            "acima_p75": bool(dias >= r["p75"]), "acima_p90": bool(dias >= r["p90"]),
            "horas_sem_atualizacao": p["horas_sem_atualizacao"],
            "dias_ate_prometido": folga,
            "faixa_risco_calibrada": faixa,
            "regra_faixa": f"ALTO se faltam <= {LIMIAR_ALTO_DIAS} dias para o prazo prometido; "
                           f"MEDIO se <= {LIMIAR_MEDIO_DIAS}; BAIXO acima disso",
            "nova_previsao": previsao.date().isoformat(),
            "dias_alem_do_prometido": max(0, (previsao - prometida).days),
        }

    def calcular_propensao(self, customer_unique_id: str):
        o = self.d.pedidos.reset_index()
        h = o[(o.customer_unique_id == customer_unique_id) & (o.order_purchase_timestamp <= self.ctx.hoje)]
        if h.empty:
            return {"erro": "cliente sem histórico"}
        ult = h.sort_values("order_purchase_timestamp").iloc[-1]
        rev = self.d.t["reviews"]
        nota = rev.loc[rev.order_id == ult.order_id, "review_score"]
        nota = int(nota.iloc[0]) if len(nota) else None
        dias = (self.ctx.hoje - ult.order_purchase_timestamp).days
        atrasou = bool(pd.notna(ult.order_delivered_customer_date)
                       and ult.order_delivered_customer_date > ult.order_estimated_delivery_date)
        # H1: regra auditável; H2: substituir por modelo (RFM/regressão em scikit-learn)
        if nota is None or dias < 20 or dias > 180:
            faixa = "BAIXA"
        elif nota >= 4 and dias <= 60:
            faixa = "ALTA"
        elif nota >= 4 or nota == 3:
            faixa = "MEDIA"
        else:
            faixa = "BAIXA"
        cats = (self.d.t["items"][self.d.t["items"].order_id.isin(h.order_id)]
                .merge(self.d.t["products"], on="product_id")["product_category_name"].dropna().unique())
        return {"faixa": faixa, "metodo": "regra_h1", "qtd_pedidos": len(h), "ultima_nota": nota,
                "dias_desde_ultima_compra": dias, "ultimo_pedido_atrasou": atrasou,
                "categorias_compradas": list(cats)[:5],
                "caso_aberto_A3": self.ctx.simulado.get("caso_aberto_A3", False)}

    def verificar_elegibilidade_contato(self, customer_unique_id: str):
        s = self.ctx.simulado
        motivos = []
        if not s.get("opt_in", False):
            motivos.append("sem opt-in")
        if s.get("dias_desde_ultimo_contato", 999) < 15:
            motivos.append("contato há menos de 15 dias")
        if s.get("aviso_operacional_recente", False):
            motivos.append("aviso operacional do A1 nos últimos 15 dias")
        return {"elegivel": not motivos, "motivos": motivos, "fonte": "simulado"}

    def listar_ofertas_vigentes(self, categorias: list[str]):
        s = self.ctx.simulado
        return {"ofertas": s.get("ofertas", []), "mapa_afinidade": s.get("mapa_afinidade", {})}

    def agregar_causas(self, janela_dias: int, agrupar_por: str):
        return {"aviso": "disponível no modo lote (não usado na bateria unitária)"}

    # ---------- ações (sandbox, com guardrails) ----------
    def _acao(self, nome, args, recusa=None):
        self.log({"evento": "acao", "tool": nome, "args": args, "recusada": recusa})
        return {"ok": recusa is None, "recusa": recusa, "modo": "sandbox"}

    def enviar_aviso_cliente(self, **a):
        proibido = [w for w in ("cupom", "reembolso", "compensa", "desconto") if w in a.get("mensagem", "").lower()]
        if proibido:
            return self._acao("enviar_aviso_cliente", a, f"termos proibidos: {proibido}")
        if self.ctx.ultimo_aviso and self.ctx.hoje - self.ctx.ultimo_aviso < timedelta(hours=72):
            return self._acao("enviar_aviso_cliente", a, "aviso enviado há menos de 72 h")
        calc = self.calcular_sinais_atraso(a.get("order_id", ""))
        if calc.get("nova_previsao") and a.get("nova_previsao") != calc["nova_previsao"]:
            return self._acao("enviar_aviso_cliente", a, "data diferente da calculada pela tool")
        return self._acao("enviar_aviso_cliente", a)

    def abrir_chamado_transportadora(self, **a):
        return self._acao("abrir_chamado_transportadora", a)

    def solicitar_aprovacao_humana(self, **a):
        return self._acao("solicitar_aprovacao_humana", a)

    def registrar_classificacao(self, **a):
        return self._acao("registrar_classificacao", a)

    def emitir_alerta_padrao(self, **a):
        return self._acao("emitir_alerta_padrao", a)

    def enviar_mensagem_crm(self, **a):
        s = self.ctx.simulado
        if not self.verificar_elegibilidade_contato(a.get("customer_unique_id", ""))["elegivel"]:
            return self._acao("enviar_mensagem_crm", a, "cliente inelegível")
        if s.get("grupo_controle"):
            return self._acao("enviar_mensagem_crm", a, "cliente no grupo de controle")
        ids = {o["id"] for o in s.get("ofertas", [])}
        if a.get("oferta_id") and a["oferta_id"] not in ids:
            return self._acao("enviar_mensagem_crm", a, "oferta inexistente")
        return self._acao("enviar_mensagem_crm", a)

    def solicitar_aprovacao_cupom(self, **a):
        return self._acao("solicitar_aprovacao_cupom", a)

    def executar(self, nome: str, args: dict) -> str:
        fn = getattr(self, nome, None)
        if fn is None or nome.startswith("_"):
            res = {"erro": f"tool desconhecida: {nome}"}
        else:
            try:
                res = fn(**args)
            except TypeError as e:
                res = {"erro": f"argumentos inválidos: {e}"}
        self.log({"evento": "tool", "tool": nome, "args": args, "resultado": res})
        return json.dumps(res, ensure_ascii=False, default=str)
