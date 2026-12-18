"""Pré-teste da regra de citação (prompt A3 v1 × v2) fora do Dify, antes do reteste na plataforma.

Reproduz a chamada do nó N5 (mesmo system prompt, mesma mensagem do usuário, claude-haiku-5-5,
max_tokens 2048, sem temperature) e aplica a checagem I8 do nó N6: toda fonte [Kx] citada precisa
estar entre as fontes recuperadas. Contextos: vazio (como no P-E02 e no P-R02 do Dify) e K3 §2 + K5 §2
(como no P-C02).

Uso: OLIST_CLAUDE_KEY=... python tests/preteste_prompt_a3_v2.py [repeticoes]
Log: logs/A3/preteste_v2_<data>.jsonl
"""
import json, os, re, sys, time
from datetime import datetime
from pathlib import Path

import anthropic

RAIZ = Path(__file__).resolve().parents[1]
REP = int(sys.argv[1]) if len(sys.argv) > 1 else 3
cli = anthropic.Anthropic(api_key=os.environ["OLIST_CLAUDE_KEY"], base_url="https://api.anthropic.com")

base = (RAIZ / "base_conhecimento/A3_base_unica_K3_K5_K6.md").read_text(encoding="utf-8")


def secao(marca):
    m = re.search(r"(## " + re.escape(marca) + r".*?)(?=\n## |\Z)", base, re.S)
    return m.group(1).strip()


VAZIO = "(nenhum trecho recuperado da base)"
CTX_C02 = "\n\n---\n\n".join([secao("[K3] §2"), secao("[K5] §2")])
CASOS = [
    ("P-E02", 3, "ok", VAZIO),
    ("P-R02", 2, "Não Recebi entre em contato comigo para a entrega no telefone [CPF], meu CPF([CPF])", VAZIO),
    ("P-C02", 1, "Paguei e não recebi. Vou no Procon.", CTX_C02),
]


def prompt(versao, ctx):
    md = (RAIZ / f"prototypes/a3-low-code/prompt_a3_{versao}.md").read_text(encoding="utf-8")
    p = re.search(r"```text\n(.*?)```", md, re.S).group(1).strip()
    return p.replace("{{modo}}", "classificacao").replace("{{contexto_recuperado}}", ctx)


saida = RAIZ / "logs/A3" / f"preteste_v2_{datetime.now():%Y%m%d-%H%M%S}.jsonl"
saida.parent.mkdir(parents=True, exist_ok=True)
resumo = {}
with saida.open("w", encoding="utf-8") as log:
    for versao in ("v1", "v2"):
        for cid, nota, texto, ctx in CASOS:
            recuperadas = set(re.findall(r"\[(K\d)\]", ctx))
            for i in range(REP):
                t0 = time.time()
                r = cli.messages.create(
                    model="claude-haiku-5-5", max_tokens=2048, system=prompt(versao, ctx),
                    messages=[{"role": "user", "content": f"Classifique a avaliação abaixo. review_id: {cid}\n"
                               f"<avaliacao>\nnota: {nota}\ntexto: {texto}\n</avaliacao>"}])
                txt = "".join(b.text for b in r.content if b.type == "text")
                try:
                    j = json.loads(txt[txt.index("{"): txt.rindex("}") + 1])
                except Exception:
                    j = {}
                citadas = set(re.findall(r"\b(K\d)\b", json.dumps(j, ensure_ascii=False)))
                viola = sorted(citadas - recuperadas)
                rota = "fallback_I8" if viola else ("critico" if j.get("critico") else
                                                    ("qualidade" if float(j.get("confianca") or 0) < 0.6 else "registro"))
                reg = {"versao": versao, "caso": cid, "rep": i + 1, "citadas": sorted(citadas), "viola_I8": viola,
                       "rota": rota, "causa": j.get("causa_principal"), "critico": j.get("critico"),
                       "confianca": j.get("confianca"), "justificativa": j.get("justificativa"),
                       "tokens_in": r.usage.input_tokens, "tokens_out": r.usage.output_tokens,
                       "seg": round(time.time() - t0, 1)}
                log.write(json.dumps(reg, ensure_ascii=False) + "\n")
                resumo.setdefault((versao, cid), []).append(rota)
                print(f"{versao} {cid} #{i+1}: rota={rota:12} causa={reg['causa']} citadas={reg['citadas']} "
                      f"tokens={reg['tokens_in']}+{reg['tokens_out']}")
print("\nResumo (rotas por execução):")
for (v, c), rotas in resumo.items():
    print(f"  {v} {c}: {rotas}")
print("Log:", saida.relative_to(RAIZ))
