"""Executa a bateria de testes de um agente com tool use e grava os logs de auditoria.

Uso:
  ant auth login   # ou defina ANTHROPIC_API_KEY
  python tests/run_bateria.py --dados <pasta_csvs> --agente A1 [--limite 10] [--modelo claude-opus-5-5]
Saída: logs/<agente>/<run_id>.jsonl (cada chamada de tool, cada resposta, tokens e a saída final)
"""
import argparse, json, os, re, sys, time
from datetime import datetime
from pathlib import Path

import anthropic

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "prototypes" / "tools"))
from olist_tools import Contexto, Dados, Tools  # noqa: E402

PROMPTS = {"A1": "agente-1-guardiao-entregas.md", "A3": "agente-2-voz-do-cliente.md",
           "A5": "agente-3-retencao-recompra.md"}
CASOS = {"A1": "casos_a1.jsonl", "A3": "casos_a3.jsonl", "A5": "casos_a5.jsonl"}


def system_prompt(agente):
    txt = (RAIZ / "prompts" / PROMPTS[agente]).read_text(encoding="utf-8")
    return re.search(r"```text\n(.*?)```", txt, re.S).group(1).strip()


def tools_do_agente(agente):
    spec = json.loads((RAIZ / "specs" / "tools-schema.json").read_text(encoding="utf-8"))
    return [{"name": t["name"], "description": t["description"], "input_schema": t["input_schema"]}
            for t in spec["tools"] if agente in t["agentes"]]


def formato_saida(agente):
    """Esquema JSON da resposta final (saída estruturada): a API só devolve JSON válido nesse formato."""
    spec = json.loads((RAIZ / "specs" / "saidas-schema.json").read_text(encoding="utf-8"))
    return {"type": "json_schema", "schema": spec[agente]}


def mensagem_inicial(agente, c):
    if agente == "A1":
        return f"Hoje é {c['hoje'][:10]}. A varredura sinalizou o pedido {c['order_id']}. Analise e aja."
    if agente == "A3":
        return (f"Nova avaliação publicada. review_id={c['review_id']} nota={c['nota']}\n"
                f"<avaliacao>\nTítulo: {c['titulo']}\nComentário: {c['comentario']}\n</avaliacao>")
    return f"Hoje é {c['hoje'][:10]}. O cliente {c['customer_unique_id']} entrou na janela de recompra."


def rodar_caso(client, modelo, agente, c, dados, log):
    ctx = Contexto(hoje=datetime.fromisoformat(str(c.get("hoje", "2018-08-01"))[:19]),
                   contatos_anteriores=c.get("contatos_anteriores", 0), simulado=c.get("simulado", {}))
    tools = Tools(dados, ctx, lambda e: log({"caso": c["id"], **e}))
    msgs = [{"role": "user", "content": mensagem_inicial(agente, c)}]
    for _ in range(12):
        resp = client.messages.create(model=modelo, max_tokens=16000, system=system_prompt(agente),
                                      tools=tools_do_agente(agente), messages=msgs,
                                      output_config={"effort": "medium", "format": formato_saida(agente)})
        log({"caso": c["id"], "evento": "resposta", "stop_reason": resp.stop_reason,
             "uso": {"entrada": resp.usage.input_tokens, "saida": resp.usage.output_tokens},
             "texto": "".join(b.text for b in resp.content if b.type == "text")})
        if resp.stop_reason == "refusal":
            return {"erro": "refusal"}
        if resp.stop_reason != "tool_use":
            texto = "".join(b.text for b in resp.content if b.type == "text")
            if resp.stop_reason == "max_tokens":
                return {"erro": "max_tokens", "texto": texto}
            m = re.search(r"\{.*\}", texto, re.S)
            try:
                return json.loads(m.group(0)) if m else {"erro": "sem JSON", "texto": texto}
            except json.JSONDecodeError:
                return {"erro": "JSON inválido", "texto": texto}
        msgs.append({"role": "assistant", "content": resp.content})
        msgs.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id, "content": tools.executar(b.name, b.input)}
            for b in resp.content if b.type == "tool_use"]})
    return {"erro": "limite de iterações"}


def criar_cliente():
    """Usa OLIST_CLAUDE_KEY quando existir (na nuvem a plataforma remove ANTHROPIC_API_KEY)."""
    chave = os.environ.get("OLIST_CLAUDE_KEY")
    if chave:
        return anthropic.Anthropic(api_key=chave, base_url="https://api.anthropic.com")
    return anthropic.Anthropic()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dados", required=True)
    ap.add_argument("--agente", choices=list(PROMPTS), required=True)
    ap.add_argument("--modelo", default="claude-opus-5-5")
    ap.add_argument("--limite", type=int, default=0)
    a = ap.parse_args()
    casos = [json.loads(l) for l in open(RAIZ / "tests" / CASOS[a.agente], encoding="utf-8")]
    casos = casos[: a.limite] if a.limite else casos
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    pasta = RAIZ / "logs" / a.agente
    pasta.mkdir(parents=True, exist_ok=True)
    arq = open(pasta / f"{run_id}.jsonl", "w", encoding="utf-8")

    def log(e):
        arq.write(json.dumps({"ts": time.time(), **e}, ensure_ascii=False, default=str) + "\n")
        arq.flush()

    log({"evento": "inicio", "agente": a.agente, "modelo": a.modelo, "prompt": PROMPTS[a.agente],
         "casos": len(casos)})
    client, dados = criar_cliente(), Dados(a.dados)
    for c in casos:
        saida = rodar_caso(client, a.modelo, a.agente, c, dados, log)
        log({"caso": c["id"], "evento": "saida_final", "saida": saida, "esperado": c.get("esperado")})
        print(c["id"], json.dumps(saida, ensure_ascii=False)[:160])
    print("log:", pasta / f"{run_id}.jsonl")


if __name__ == "__main__":
    main()
