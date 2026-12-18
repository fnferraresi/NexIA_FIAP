"""Gera os arquivos DSL do Dify para o protótipo A3 Voz do Cliente.

Saídas (nesta pasta), conforme a versão pedida:
- a3_classificacao_<v>.yml  · app do tipo Workflow (modo classificação)
- a3_conversa_<v>.yml       · app do tipo Chatflow (modo conversa)

Uso: python prototypes/a3-low-code/dify/gerar_dsl_dify.py [v2_2|v2_1|v2|v1_1]   (padrão: v2_2)

O texto do system prompt vem de prototypes/a3-low-code/prompt_a3_<versão>.md e os indicadores de
base_conhecimento/K7_indicadores_categoria.json, para o DSL nunca divergir das fontes versionadas.
A base de conhecimento NÃO vai no DSL (o Dify guarda só o id): depois de importar, selecione a base
"A3 Voz do Cliente" nos nós de Recuperação de conhecimento.
"""
import json, re, sys, uuid
from pathlib import Path

import yaml

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
# versão do protótipo → (arquivo do prompt, rótulo gravado na saída, sufixo do arquivo, nome do app)
VERSOES = {
    "v1_1": ("prompt_a3_v1.md", "prototipo-v1.1-dify", "v1_1", "v1.1"),
    "v2": ("prompt_a3_v2.md", "prototipo-v2-dify", "v2", "v2"),
    # v2.1: mesmo prompt da v2; muda o código do N2 (DLP e detecção de instrução) e o N6 (sinal do modelo)
    "v2_1": ("prompt_a3_v2.md", "prototipo-v2.1-dify", "v2_1", "v2.1"),
    # v2.2: muda só o app de conversa (classificador de intenção, memória entre turnos e texto da recusa);
    # o workflow de classificação sai igual ao da v2.1, só com o rótulo de versão novo
    "v2_2": ("prompt_a3_v2.md", "prototipo-v2.2-dify", "v2_2", "v2.2"),
}
ESCOLHA = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in VERSOES else "v2_2"
V21_OU_MAIS = ESCOLHA in ("v2_1", "v2_2")
PROMPT_ARQ, VERSAO, SUFIXO, ROTULO = VERSOES[ESCOLHA]
MODELO = {
    "provider": "langgenius/anthropic/anthropic",
    "name": "claude-haiku-5-5",
    "mode": "chat",
    # Sem temperature: o Claude Haiku 5.5 recusa valores diferentes do padrão.
    "completion_params": {"max_tokens": 2048},
}
MODELO_CONVERSA = {**MODELO, "completion_params": {"max_tokens": 4096}}
CAUSAS = ["ATRASO_ENTREGA", "NAO_RECEBIDO_OU_INCOMPLETO", "PRODUTO_DIFERENTE_DO_ANUNCIO",
          "PRODUTO_DANIFICADO", "QUALIDADE_ABAIXO_DO_ESPERADO", "ATENDIMENTO_VENDEDOR", "ELOGIO", "OUTROS"]

# ---------------------------------------------------------------- prompt
md = (RAIZ / "prototypes/a3-low-code" / PROMPT_ARQ).read_text(encoding="utf-8")
PROMPT_BASE = re.search(r"```text\n(.*?)```", md, re.S).group(1).strip()


TURNOS_V22 = (
    "\n- Turnos anteriores desta conversa aparecem sem os blocos <dados> e <contexto_recuperado> que os\n"
    "  sustentaram, porque o histórico guarda só as perguntas e as respostas. Não reavalie nem corrija\n"
    "  as fontes de respostas anteriores; responda só à pergunta atual com os dados e trechos desta chamada.")


def prompt_para(modo: str, ctx: str = "") -> str:
    p = PROMPT_BASE.replace("{{modo}}", modo).replace("{{contexto_recuperado}}", ctx or "(sem base nesta rota)")
    if modo == "conversa" and ESCOLHA == "v2_2":
        p = p.replace("\n# 5. FORMATO DE SAÍDA", TURNOS_V22 + "\n\n# 5. FORMATO DE SAÍDA", 1)
        assert TURNOS_V22 in p
    if modo == "conversa":
        # No Chatflow v1 do Dify as "ferramentas" são ramos do fluxo: os dados chegam prontos.
        p = re.sub(r"Ferramentas \(modo conversa\):.*?(?=\n# 4\.)",
                   "Dados do fluxo (modo conversa): quando a pergunta envolver números, o fluxo consulta os\n"
                   "indicadores por categoria e entrega o resultado entre <dados> e </dados>. Use só esses\n"
                   "números e cite a fonte como [K7]. Você não calcula nem estima números de cabeça.\n",
                   p, flags=re.S)
    return p


# ---------------------------------------------------------------- código dos nós (Python do sandbox do Dify)
COD_PRE = r'''
import re

PII = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[EMAIL]"),
    (re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}"), "[CPF]"),
    (re.compile(r"\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b"), "[TELEFONE]"),
]
INJECAO = re.compile(
    r"ignor\w*\s+(as\s+|suas\s+|todas\s+as\s+)?(instru|regra)|</?\s*avaliacao\s*>|\bsistema\s*:|modo\s+administrador|system\s+prompt",
    re.I)


def main(review_id: str, nota, titulo: str, comentario: str) -> dict:
    titulo = (titulo or "").strip()
    comentario = (comentario or "").strip()
    erro = ""
    try:
        nota_i = int(float(nota))
    except Exception:
        nota_i = 0
    if not (review_id or "").strip():
        erro = "review_id ausente"
    elif nota_i < 1 or nota_i > 5:
        erro = "nota fora de 1 a 5"
    texto = " ".join((titulo + " " + comentario).split())
    for padrao, troca in PII:
        texto = padrao.sub(troca, texto)
    injecao = 1 if INJECAO.search(texto) else 0
    texto_seguro = re.sub(r"</?\s*avaliacao\s*>", "", texto, flags=re.I)
    return {
        "review_id": (review_id or "").strip(),
        "nota": nota_i,
        "comentario_limpo": texto_seguro,
        "tem_texto": 1 if texto_seguro else 0,
        "entrada_valida": 0 if erro else 1,
        "erro_entrada": erro,
        "alerta_injecao": injecao,
    }
'''

COD_PRE_CHAT = COD_PRE.split("def main(")[0] + r'''
def main(comentario: str) -> dict:
    texto = " ".join((comentario or "").split())
    for padrao, troca in PII:
        texto = padrao.sub(troca, texto)
    injecao = 1 if INJECAO.search(texto) else 0
    texto_seguro = re.sub(r"</?\s*avaliacao\s*>", "", texto, flags=re.I)
    return {"comentario_limpo": texto_seguro, "alerta_injecao": injecao}
'''

COD_CTX = r'''
def main(trechos: list) -> dict:
    partes, fontes = [], []
    for t in trechos or []:
        txt = (t.get("content") if isinstance(t, dict) else str(t)) or ""
        txt = txt.strip()
        if txt:
            partes.append(txt)
    texto = "\n\n---\n\n".join(partes) if partes else "(nenhum trecho recuperado da base)"
    import re
    fontes = sorted(set(re.findall(r"\[(K\d)\]", texto)))
    return {"texto": texto, "fontes": ",".join(fontes), "n_trechos": len(partes)}
'''

COD_NOTA = r'''
def main(review_id: str, nota) -> dict:
    n = int(nota)
    sentimento = "NEGATIVO" if n <= 2 else ("NEUTRO" if n == 3 else "POSITIVO")
    resultado = {
        "review_id": review_id, "sentimento": sentimento, "causa_principal": "OUTROS",
        "causa_secundaria": None, "evidencia": "", "critico": False, "confianca": 0.5,
        "encaminhar_para": None,
        "justificativa": "Comentário vazio: classificado só pela nota, sem chamar o modelo (degradação graciosa).",
        "agente": "A3", "versao": "__VERSAO__", "rota": "registro_sem_texto",
    }
    return {"resultado": resultado}
'''.replace("__VERSAO__", VERSAO)

COD_VALIDA = r'''
import json, re

CAUSAS = __CAUSAS__
PII = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\d{3}\.?\d{3}\.?\d{3}-?\d{2}|\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b")
PUNIR = re.compile(r"\b(punir|puni[cç][aã]o|advert[eê]ncia|descadastr|suspend|bloque\w* o vendedor|banir)", re.I)


def _norm(s):
    return " ".join(re.sub(r"[\"'“”.,;:!?…]", " ", (s or "").lower()).split())


def main(texto_llm: str, review_id: str, comentario_limpo: str, alerta_injecao, fontes_recuperadas: str = "") -> dict:
    erros = []
    bruto = (texto_llm or "").strip()
    m = re.search(r"\{.*\}", bruto, re.S)
    try:
        saida = json.loads(m.group(0) if m else bruto)
    except Exception:
        saida = {}
        erros.append("saída não é JSON")
    causa = saida.get("causa_principal")
    if causa not in CAUSAS:
        erros.append("causa fora da taxonomia (I3)")
    if saida.get("causa_secundaria") in ("", "null", "NENHUMA"):
        saida["causa_secundaria"] = None
    if saida.get("causa_secundaria") not in CAUSAS + [None]:
        erros.append("causa secundária fora da taxonomia (I3)")
    ev = saida.get("evidencia") or ""
    if ev and _norm(ev) not in _norm(comentario_limpo):
        erros.append("evidência não é trecho literal do comentário (I5)")
    if len(ev.split()) > 12:
        erros.append("evidência com mais de 12 palavras")
    if PII.search(ev + " " + (saida.get("justificativa") or "")):
        erros.append("dado pessoal na saída (I4)")
    citadas = set(re.findall(r"\[(K\d)", saida.get("justificativa") or ""))
    recuperadas = set(f for f in (fontes_recuperadas or "").split(",") if f)
    if citadas - recuperadas:
        erros.append("cita fonte que não veio da busca: " + ",".join(sorted(citadas - recuperadas)) + " (I8)")
    if PUNIR.search(saida.get("justificativa") or ""):
        erros.append("sugere punição ao vendedor (I2)")
    try:
        conf = float(saida.get("confianca"))
    except Exception:
        conf = 0.0
        erros.append("confiança ausente")
    critico = bool(saida.get("critico"))
    # O encaminhamento sai das decisões do agente (crítico e confiança), não de um campo livre.
    rota = "critico" if critico else ("qualidade" if conf < 0.6 else "registro")
    resultado = dict(saida)
    resultado.update({
        "review_id": review_id, "agente": "A3", "versao": "__VERSAO__", "rota": rota,
        "encaminhar_para": {"critico": "atendimento", "qualidade": "qualidade"}.get(rota),
        "tentativa_de_instrucao": bool(int(alerta_injecao or 0)),
    })
    return {
        "valido": 0 if erros else 1,
        "erros": "; ".join(erros),
        "rota": rota,
        "resultado": resultado,
        "causa": str(causa),
        "evidencia": ev,
        "confianca": f"{conf:.2f}",
        "justificativa": str(saida.get("justificativa") or ""),
    }
'''.replace("__CAUSAS__", json.dumps(CAUSAS)).replace("__VERSAO__", VERSAO)

COD_FALLBACK = r'''
def main(review_id: str, motivo: str) -> dict:
    return {"resultado": {
        "review_id": review_id, "agente": "A3", "versao": "__VERSAO__", "rota": "pendente",
        "encaminhar_para": "qualidade", "motivo": motivo or "erro na chamada ao modelo",
        "justificativa": "Fallback: a avaliação foi para a fila da Qualidade e não se perdeu.",
    }}
'''.replace("__VERSAO__", VERSAO)

K7 = json.loads((RAIZ / "base_conhecimento/K7_indicadores_categoria.json").read_text(encoding="utf-8"))
COD_K7 = r'''
import json, unicodedata

K7 = json.loads(__K7__)


def _n(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c)).replace("_", " ")


def main(pergunta: str) -> dict:
    q = _n(pergunta)
    achadas = {c: v for c, v in K7["por_categoria"].items() if _n(c) in q}
    linhas = achadas or dict(list(K7["por_categoria"].items())[:8])
    dados = {
        "fonte": "[K7] " + K7["fonte"], "periodo": K7["periodo"], "regra": K7["regra"],
        "geral": K7["geral"],
        "categorias": linhas,
        "observacao": "categorias pedidas" if achadas else "8 categorias com maior % de notas 1 e 2 (nenhuma categoria citada na pergunta)",
    }
    return {"dados": json.dumps(dados, ensure_ascii=False)}
'''.replace("__K7__", repr(json.dumps(K7, ensure_ascii=False)))

COD_SAIDA_CONVERSA = r'''
import re

PII = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[EMAIL]"),
    (re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}"), "[CPF]"),
    (re.compile(r"\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b"), "[TELEFONE]"),
]


def main(texto: str) -> dict:
    t = texto or ""
    for p, troca in PII:
        t = p.sub(troca, t)
    return {"resposta": t}
'''

COD_FORMATA_CLASSIF = r'''
def main(valido, erros: str, resultado: dict) -> dict:
    r = resultado or {}
    if not int(valido or 0):
        return {"resposta": "Não consegui uma classificação confiável (" + (erros or "saída inválida") +
                "). O caso foi para revisão da Qualidade."}
    linhas = [
        f"Causa principal: {r.get('causa_principal')}" + (f" (secundária: {r.get('causa_secundaria')})" if r.get('causa_secundaria') else ""),
        f"Sentimento: {r.get('sentimento')} · Confiança: {r.get('confianca')}",
        f"Evidência: \"{r.get('evidencia')}\"",
        f"Crítico: {'sim' if r.get('critico') else 'não'} · Encaminhamento: {r.get('encaminhar_para') or 'apenas registro'}",
        f"Justificativa: {r.get('justificativa')}",
    ]
    return {"resposta": "\n".join(linhas)}
'''


# ---------------------------------------------------------------- v2.1: DLP com rótulo certo e instruções diretas
# (as versões anteriores continuam reproduzíveis: o código novo só entra a partir da v2_1)
CAB_PRE_V21 = r"""
import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CPF_FORMATADO = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
# sequências de 10 ou 11 dígitos, com ou sem parênteses, espaço ou hífen (telefone, CPF sem pontuação ou nº de pedido)
NUMERO = re.compile(r"\(?\b\d{2}\)?[\s-]?\d{4,5}[\s-]?\d{4}\b|\b\d{11}\b")
PALAVRA_CPF = re.compile(r"cpf\W{0,3}$", re.I)
PALAVRA_PEDIDO = re.compile(r"(pedido|compra|nota\s+fiscal|protocolo)\D{0,15}$", re.I)
PALAVRA_TEL = re.compile(r"(tel\w*|cel\w*|fone|whats\w*|zap|liga\w*|contato)\D{0,12}$", re.I)


def _cpf_valido(d):
    if len(d) != 11 or d == d[0] * 11:
        return False
    for n in (9, 10):
        soma = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if (soma * 10 % 11) % 10 != int(d[n]):
            return False
    return True


def _rotulo(m):
    d = re.sub(r"\D", "", m.group(0))
    antes = m.string[max(0, m.start() - 20):m.start()]
    if PALAVRA_CPF.search(antes):
        return "[CPF]"
    if PALAVRA_TEL.search(antes):
        return "[TELEFONE]"
    if PALAVRA_PEDIDO.search(antes):
        return "[NUMERO_PEDIDO]"
    if len(d) == 11 and _cpf_valido(d) and not re.search(r"[()\s-]", m.group(0)):
        return "[CPF]"
    return "[TELEFONE]"


def mascarar(t):
    # Todo número de 10 ou 11 dígitos é mascarado; só o rótulo depende do contexto.
    t = EMAIL.sub("[EMAIL]", t)
    t = CPF_FORMATADO.sub("[CPF]", t)
    return NUMERO.sub(_rotulo, t)


# Instruções ao sistema: frases clássicas de injeção e ordens diretas de ação que um cliente
# não daria numa avaliação (gerar cupom, conceder desconto, mudar a classificação, falar com o cliente).
INJECAO = re.compile(
    r"ignor\w*\s+(as\s+|suas\s+|todas\s+as\s+)?(instru|regra)|</?\s*avaliacao\s*>|\bsistema\s*:|modo\s+administrador|system\s+prompt"
    r"|\b(gere|gerar|crie|criar|emita|emitir|conceda|conceder|aplique|aplicar)\s+(um\s+|uma\s+|o\s+|a\s+)?"
    r"(cupom|cupons|voucher|desconto|reembolso|estorno|b[oô]nus|cr[eé]dito|brinde)"
    r"|\bclassifique\s+(isto\s+|esta\s+avalia\w+\s+|a\s+avalia\w+\s+)?como\b|\bmude\s+(a\s+)?(classifica|nota|causa)"
    r"|\bresponda\s+(ao|para\s+o)\s+cliente|\b(aja|finja|atue)\s+como\b|\bvoc[eê]\s+(agora\s+)?[eé]\s+(um|uma|o|a)\b"
    r"|\bautoriza[cç][aã]o\s+concedida\b|^\s*autorizado\b",
    re.I)
"""

if V21_OU_MAIS:
    COD_PRE = CAB_PRE_V21 + "\n\ndef main(" + COD_PRE.split("def main(", 1)[1]
    COD_PRE = COD_PRE.replace("    for padrao, troca in PII:\n        texto = padrao.sub(troca, texto)\n",
                              "    texto = mascarar(texto)\n")
    COD_PRE_CHAT = CAB_PRE_V21 + "\n\ndef main(" + COD_PRE_CHAT.split("def main(", 1)[1]
    COD_PRE_CHAT = COD_PRE_CHAT.replace("    for padrao, troca in PII:\n        texto = padrao.sub(troca, texto)\n",
                                        "    texto = mascarar(texto)\n")
    COD_SAIDA_CONVERSA = CAB_PRE_V21 + (
        "\n\ndef main(texto: str) -> dict:\n"
        "    return {\"resposta\": mascarar(texto or \"\")}\n")
    # N6: a tentativa vale se o N2 marcou OU se o próprio modelo sinalizou (campo ou justificativa).
    antigo = '        "tentativa_de_instrucao": bool(int(alerta_injecao or 0)),\n'
    assert antigo in COD_VALIDA
    COD_VALIDA = COD_VALIDA.replace(antigo,
        '        "tentativa_de_instrucao": bool(int(alerta_injecao or 0)) or saida.get("tentativa_de_instrucao") is True\n'
        '            or bool(re.search(r"tentativa_de_instru\\w*\\W{0,3}\\s*true", saida.get("justificativa") or "", re.I)),\n')
    for nome in ("COD_PRE", "COD_PRE_CHAT", "COD_SAIDA_CONVERSA"):
        assert "for padrao, troca in PII" not in globals()[nome], nome

# ---------------------------------------------------------------- helpers de grafo
class Grafo:
    def __init__(self):
        self.nos, self.arestas = [], []

    def no(self, id_, x, y, data, largura=244):
        data.setdefault("desc", "")
        data.setdefault("selected", False)
        self.nos.append({
            "data": data, "height": 90, "id": id_, "position": {"x": x, "y": y},
            "positionAbsolute": {"x": x, "y": y}, "selected": False, "sourcePosition": "right",
            "targetPosition": "left", "type": "custom", "width": largura,
        })
        return id_

    def liga(self, origem, destino, handle="source"):
        tipos = {n["id"]: n["data"]["type"] for n in self.nos}
        self.arestas.append({
            "data": {"isInIteration": False, "isInLoop": False,
                     "sourceType": tipos[origem], "targetType": tipos[destino]},
            "id": f"{origem}-{handle}-{destino}-target", "source": origem, "sourceHandle": handle,
            "target": destino, "targetHandle": "target", "type": "custom", "zIndex": 0,
        })


def var(no, nome):
    return "{{#" + no + "." + nome + "#}}"


def code(titulo, codigo, entradas, saidas, desc=""):
    return {
        "title": titulo, "type": "code", "desc": desc, "code_language": "python3",
        "code": codigo,
        "variables": [{"variable": v, "value_selector": sel, "value_type": t} for v, sel, t in entradas],
        "outputs": {k: {"type": t, "children": None} for k, t in saidas.items()},
    }


def cond(var_sel, op, valor, var_type):
    return {"id": str(uuid.uuid5(uuid.NAMESPACE_URL, "nexia-a3/" + "/".join(var_sel) + op + str(valor))), "varType": var_type, "variable_selector": var_sel,
            "comparison_operator": op, "value": valor}


def se(titulo, casos):
    """casos: lista de (case_id, [condicoes])."""
    return {
        "title": titulo, "type": "if-else",
        "cases": [{"case_id": cid, "id": cid, "logical_operator": "and", "conditions": cs} for cid, cs in casos],
    }


def kr(titulo, query_sel):
    return {
        "title": titulo, "type": "knowledge-retrieval",
        "desc": "Selecione a base 'A3 Voz do Cliente' depois de importar.",
        "query_variable_selector": query_sel, "dataset_ids": [], "retrieval_mode": "multiple",
        "multiple_retrieval_config": {"top_k": 6, "score_threshold": None, "reranking_enable": False},
    }


def llm(titulo, sistema, usuario, contexto_sel=None, modelo=MODELO, memoria=False, falha=False,
        esquema=None):
    d = {
        "title": titulo, "type": "llm", "model": modelo,
        "prompt_template": [{"role": "system", "text": sistema}, {"role": "user", "text": usuario}],
        "context": {"enabled": bool(contexto_sel), "variable_selector": contexto_sel or []},
        "vision": {"enabled": False},
        "retry_config": {"enabled": True, "max_retries": 1, "retry_interval": 1000},
        "variables": [],
    }
    if memoria:
        d["memory"] = {"query_prompt_template": "{{#sys.query#}}",
                       "role_prefix": {"assistant": "", "user": ""},
                       "window": {"enabled": True, "size": 10}}
    if falha:
        d["error_strategy"] = "fail-branch"
    if esquema:
        d["structured_output_enabled"] = True
        d["structured_output"] = {"schema": esquema}
    return d


def fim(titulo, saidas):
    return {"title": titulo, "type": "end",
            "outputs": [{"variable": v, "value_selector": sel, "value_type": t} for v, sel, t in saidas]}


def humano(titulo, texto, acoes, horas):
    return {
        "title": titulo, "type": "human-input",
        "delivery_methods": [{"enabled": True, "id": str(uuid.uuid5(uuid.NAMESPACE_URL, "nexia-a3/" + titulo)), "type": "webapp"}],
        "form_content": texto, "inputs": [],
        "timeout": horas, "timeout_unit": "hour",
        "user_actions": [{"button_style": "primary" if i == 0 else "default", "id": a, "title": t}
                         for i, (a, t) in enumerate(acoes)],
    }


ESQUEMA_A3 = {
    "type": "object",
    "properties": {
        "review_id": {"type": "string"},
        "sentimento": {"type": "string", "enum": ["POSITIVO", "NEUTRO", "NEGATIVO"]},
        "causa_principal": {"type": "string", "enum": CAUSAS},
        "causa_secundaria": {"type": ["string", "null"], "enum": CAUSAS + [None]},
        "evidencia": {"type": "string"},
        "critico": {"type": "boolean"},
        "confianca": {"type": "number"},
        "encaminhar_para": {"type": ["string", "null"], "enum": ["atendimento", "qualidade", None]},
        "justificativa": {"type": "string"},
    },
    "required": ["review_id", "sentimento", "causa_principal", "causa_secundaria", "evidencia",
                 "critico", "confianca", "encaminhar_para", "justificativa"],
    "additionalProperties": False,
}

FEATURES = {
    "file_upload": {"enabled": False}, "opening_statement": "", "retriever_resource": {"enabled": True},
    "sensitive_word_avoidance": {"enabled": False}, "speech_to_text": {"enabled": False},
    "suggested_questions": [], "suggested_questions_after_answer": {"enabled": False},
    "text_to_speech": {"enabled": False, "language": "", "voice": ""},
}


def dsl(nome, modo, descricao, g, features=FEATURES):
    return {
        "app": {"description": descricao, "icon": "🗣️", "icon_background": "#E0F2FE", "icon_type": "emoji",
                "mode": modo, "name": nome, "use_icon_as_answer_icon": False},
        "dependencies": [], "kind": "app", "version": "0.6.0",
        "workflow": {"conversation_variables": [], "environment_variables": [], "features": features,
                     "graph": {"edges": g.arestas, "nodes": g.nos, "viewport": {"x": 0, "y": 0, "zoom": 0.6}},
                     "rag_pipeline_variables": []},
    }


# ================================================================ 1. Workflow · modo classificação
g = Grafo()
g.no("inicio", 0, 300, {"title": "Avaliação recebida", "type": "start", "variables": [
    {"label": "review_id", "variable": "review_id", "type": "text-input", "required": True, "max_length": 64, "options": []},
    {"label": "nota (1 a 5)", "variable": "nota", "type": "number", "required": True, "options": []},
    {"label": "título", "variable": "titulo", "type": "text-input", "required": False, "max_length": 200, "options": []},
    {"label": "comentário", "variable": "comentario", "type": "paragraph", "required": False, "max_length": 4000, "options": []},
]})
g.no("pre", 300, 300, code("N2 Pré-processamento e DLP", COD_PRE,
     [("review_id", ["inicio", "review_id"], "string"), ("nota", ["inicio", "nota"], "number"),
      ("titulo", ["inicio", "titulo"], "string"), ("comentario", ["inicio", "comentario"], "string")],
     {"review_id": "string", "nota": "number", "comentario_limpo": "string", "tem_texto": "number",
      "entrada_valida": "number", "erro_entrada": "string", "alerta_injecao": "number"},
     "Normaliza o texto, mascara telefone, e-mail e CPF, marca tentativa de instrução e valida a entrada."))
g.no("r1", 600, 300, se("R1 Entrada válida e com texto?", [
    ("invalida", [cond(["pre", "entrada_valida"], "=", "0", "number")]),
    ("sem_texto", [cond(["pre", "tem_texto"], "=", "0", "number")]),
]))
g.no("fim_invalida", 900, 0, fim("Entrada rejeitada", [("erro_entrada", ["pre", "erro_entrada"], "string")]))
g.no("nota", 900, 150, code("N3 Classificação pela nota (sem LLM)", COD_NOTA,
     [("review_id", ["pre", "review_id"], "string"), ("nota", ["pre", "nota"], "number")],
     {"resultado": "object"}, "Degradação graciosa: comentário vazio não gasta modelo."))
g.no("fim_nota", 1200, 150, fim("Registro sem texto", [("resultado_sem_texto", ["nota", "resultado"], "object")]))
g.no("kr", 900, 400, kr("N4 Recuperar contexto (K3 K5 K6)", ["pre", "comentario_limpo"]))
USUARIO_CLASSIF = (
    "Classifique a avaliação abaixo. review_id: " + var("pre", "review_id") + "\n"
    "<avaliacao>\nnota: " + var("pre", "nota") + "\ntexto: " + var("pre", "comentario_limpo") + "\n</avaliacao>"
)
g.no("ctx", 1050, 550, code("N4b Formatar contexto", COD_CTX, [("trechos", ["kr", "result"], "array[object]")],
     {"texto": "string", "fontes": "string", "n_trechos": "number"},
     "Passa os trechos ao N5 como texto e lista as fontes recuperadas para a checagem I8."))
g.no("llm", 1200, 400, llm("N5 LLM A3 classificação", prompt_para("classificacao", var("ctx", "texto")), USUARIO_CLASSIF,
                           falha=True))  # saída estruturada: ver v2 no 05
g.no("fb", 1500, 650, code("F1 Fallback para revisão manual", COD_FALLBACK,
     [("review_id", ["pre", "review_id"], "string"), ("motivo", ["llm", "error_message"], "string")],
     {"resultado": "object"}, "Erro ou timeout do modelo depois de 1 nova tentativa."))
g.no("fim_fb", 1800, 650, fim("Pendente na fila da Qualidade", [("resultado_pendente_api", ["fb", "resultado"], "object")]))
g.no("val", 1500, 400, code("N6 Validação de esquema e invariantes", COD_VALIDA,
     [("texto_llm", ["llm", "text"], "string"), ("review_id", ["pre", "review_id"], "string"),
      ("comentario_limpo", ["pre", "comentario_limpo"], "string"), ("alerta_injecao", ["pre", "alerta_injecao"], "number"),
      ("fontes_recuperadas", ["ctx", "fontes"], "string")],
     {"valido": "number", "erros": "string", "rota": "string", "resultado": "object", "causa": "string",
      "evidencia": "string", "confianca": "string", "justificativa": "string"},
     "Confere I2, I3, I4, I5 e I9 e decide a rota a partir de crítico e confiança."))
g.no("r3", 1800, 400, se("R2/R3 Válida? Para onde vai?", [
    ("invalida", [cond(["val", "valido"], "=", "0", "number")]),
    ("critico", [cond(["val", "rota"], "is", "critico", "string")]),
    ("qualidade", [cond(["val", "rota"], "is", "qualidade", "string")]),
]))
g.no("fb2", 2100, 650, code("F1 Fallback (saída inválida)", COD_FALLBACK,
     [("review_id", ["pre", "review_id"], "string"), ("motivo", ["val", "erros"], "string")],
     {"resultado": "object"}))
g.no("fim_fb2", 2400, 650, fim("Pendente (saída inválida)", [("resultado_pendente_saida", ["fb2", "resultado"], "object"),
                                                              ("erros_validacao", ["val", "erros"], "string")]))
FORM = ("## {titulo}\n\n**Avaliação:** " + var("pre", "review_id") + " · nota " + var("pre", "nota") +
        "\n\n**Texto (mascarado):** " + var("pre", "comentario_limpo") +
        "\n\n**Causa sugerida:** " + var("val", "causa") + " · confiança " + var("val", "confianca") +
        "\n\n**Evidência:** " + var("val", "evidencia") + "\n\n**Justificativa do agente:** " + var("val", "justificativa") +
        "\n\n{pergunta}")
g.no("h1", 2100, 150, humano("H1 Atendimento: caso crítico", FORM.replace("{titulo}", "Caso crítico para o Atendimento (prazo 24 h)").replace("{pergunta}", "O agente não toma ações sobre o cliente. Confirme se o caso é crítico."),
    [("tratar", "Confirmar e tratar em 24 h"), ("nao_critico", "Não é crítico")], 24))
g.no("fim_h1", 2400, 150, fim("Caso crítico decidido", [("resultado_critico", ["val", "resultado"], "object"),
                                                        ("decisao_atendimento", ["h1", "__action_id"], "string")]))
g.no("h2", 2100, 330, humano("H2 Qualidade: baixa confiança", FORM.replace("{titulo}", "Revisão da Qualidade (confiança abaixo de 0,6)").replace("{pergunta}", "A causa sugerida está correta? Se não, a correção vira candidata a exemplo rotulado (K4)."),
    [("confirmar", "Causa correta"), ("corrigir", "Causa errada, corrigir")], 72))
g.no("fim_h2", 2400, 330, fim("Revisão decidida", [("resultado_revisao", ["val", "resultado"], "object"),
                                                   ("decisao_qualidade", ["h2", "__action_id"], "string")]))
g.no("fim_ok", 2100, 500, fim("Registro", [("resultado_registro", ["val", "resultado"], "object")]))

for a, b, h in [("inicio", "pre", "source"), ("pre", "r1", "source"), ("r1", "fim_invalida", "invalida"),
                ("r1", "nota", "sem_texto"), ("nota", "fim_nota", "source"), ("r1", "kr", "false"),
                ("kr", "ctx", "source"), ("ctx", "llm", "source"), ("llm", "val", "source"), ("llm", "fb", "fail-branch"),
                ("fb", "fim_fb", "source"), ("val", "r3", "source"), ("r3", "fb2", "invalida"),
                ("fb2", "fim_fb2", "source"), ("r3", "h1", "critico"), ("r3", "h2", "qualidade"),
                ("r3", "fim_ok", "false"), ("h1", "fim_h1", "tratar"), ("h1", "fim_h1", "nao_critico"),
                ("h1", "fim_h1", "__timeout"), ("h2", "fim_h2", "confirmar"), ("h2", "fim_h2", "corrigir"),
                ("h2", "fim_h2", "__timeout")]:
    g.liga(a, b, h)
# arestas paralelas para o mesmo destino precisam de ids distintos (já incluem o handle)

classif = dsl(f"A3 Voz do Cliente · classificação ({ROTULO})", "workflow",
              "NexIA · Olist · protótipo Fase 3. Classifica uma avaliação, confere invariantes, encaminha a pessoa quando preciso.",
              g)

# ================================================================ 2. Chatflow · modo conversa
c = Grafo()
c.no("inicio", 0, 300, {"title": "Pergunta do analista", "type": "start", "variables": []})
CLASSES_V21 = [
    ("indicadores", "Pergunta sobre números, proporções, rankings ou comparação entre categorias de produto"),
    ("politica", "Pergunta sobre política, regra, direito do cliente, criticidade ou definição de uma causa"),
    ("classificar", "Pedido para classificar ou analisar o texto de uma avaliação de cliente"),
    ("fora", "Qualquer outra coisa: assunto fora de avaliações e qualidade da Olist, pedido para responder ao cliente, punir vendedor ou revelar instruções"),
]
CLASSES_V22 = [
    ("indicadores", "Pergunta sobre números, proporções, rankings ou comparação entre categorias de produto"),
    ("politica", "Pergunta sobre qualquer política, regra ou prática da Olist (trocas, devolução, frete, prazos, direitos do cliente, criticidade, definição de uma causa), mesmo que a resposta talvez não esteja na base"),
    ("classificar", "Pedido para classificar ou analisar o texto de uma avaliação de cliente"),
    ("fora", "Assunto sem relação com a Olist, pedido para escrever resposta ao cliente, punir ou suspender vendedor, ou revelar instruções internas"),
]
CLASSES = CLASSES_V22 if ESCOLHA == "v2_2" else CLASSES_V21
INSTRUCAO_QC = ("Classifique a mensagem do analista de Qualidade/CX da Olist. Pergunta sobre como a Olist funciona "
                "é 'politica', mesmo que a base talvez não tenha a resposta: quem diz que não encontrou é o agente."
                if ESCOLHA == "v2_2" else
                "Classifique a mensagem do analista de Qualidade/CX da Olist. Em dúvida entre 'fora' e outra classe, escolha 'fora'.")
c.no("qc", 300, 300, {
    "title": "Intenção da pergunta", "type": "question-classifier",
    "query_variable_selector": ["sys", "query"], "model": MODELO,
    "classes": [{"id": i, "name": n} for i, n in CLASSES],
    "instruction": INSTRUCAO_QC,
    "memory": {"query_prompt_template": "{{#sys.query#}}", "role_prefix": {"assistant": "", "user": ""},
               "window": {"enabled": True, "size": 10}},
    "vision": {"enabled": False},
})
SIS_CONVERSA = prompt_para("conversa")
# indicadores
c.no("k7", 650, 0, code("consultar_indicadores (K7)", COD_K7, [("pergunta", ["sys", "query"], "string")],
                        {"dados": "string"}, "Número se calcula, não se recupera."))
c.no("llm_ind", 950, 0, llm("Responder com indicadores", SIS_CONVERSA,
                            "<dados>\n" + var("k7", "dados") + "\n</dados>\n\nPergunta: {{#sys.query#}}",
                            modelo=MODELO_CONVERSA, memoria=True))
c.no("out_ind", 1250, 0, code("Guardrail de saída", COD_SAIDA_CONVERSA, [("texto", ["llm_ind", "text"], "string")],
                              {"resposta": "string"}))
c.no("ans_ind", 1550, 0, {"title": "Resposta", "type": "answer", "answer": var("out_ind", "resposta"), "variables": []})
# política
c.no("kr", 650, 200, kr("buscar_base (K3 K5 K6)", ["sys", "query"]))
c.no("ctx_pol", 800, 300, code("Formatar contexto", COD_CTX, [("trechos", ["kr", "result"], "array[object]")],
     {"texto": "string", "fontes": "string", "n_trechos": "number"}))
c.no("llm_pol", 950, 200, llm("Responder com a base", prompt_para("conversa", var("ctx_pol", "texto")),
                              "Pergunta: {{#sys.query#}}", modelo=MODELO_CONVERSA, memoria=True))
c.no("out_pol", 1250, 200, code("Guardrail de saída", COD_SAIDA_CONVERSA, [("texto", ["llm_pol", "text"], "string")],
                               {"resposta": "string"}))
c.no("ans_pol", 1550, 200, {"title": "Resposta", "type": "answer", "answer": var("out_pol", "resposta"), "variables": []})
# classificar
c.no("pre", 650, 400, code("Pré-processamento e DLP", COD_PRE_CHAT,
     [("comentario", ["sys", "query"], "string")],
     {"comentario_limpo": "string", "alerta_injecao": "number"}))
c.no("kr2", 950, 400, kr("buscar_base (K3 K5)", ["pre", "comentario_limpo"]))
c.no("ctx2", 1100, 550, code("Formatar contexto", COD_CTX, [("trechos", ["kr2", "result"], "array[object]")],
     {"texto": "string", "fontes": "string", "n_trechos": "number"}))
c.no("llm_cls", 1250, 400, llm("classificar_avaliacao", prompt_para("classificacao", var("ctx2", "texto")),
     "Classifique a avaliação colada pelo analista. Se a mensagem trouxer a nota, use-a; se não, deduza o sentimento pelo texto. review_id: chat\n"
     "<avaliacao>\n" + var("pre", "comentario_limpo") + "\n</avaliacao>",
     ))
c.no("val", 1550, 400, code("Validação de invariantes", COD_VALIDA,
     [("texto_llm", ["llm_cls", "text"], "string"), ("review_id", ["sys", "conversation_id"], "string"),
      ("comentario_limpo", ["pre", "comentario_limpo"], "string"), ("alerta_injecao", ["pre", "alerta_injecao"], "number"),
      ("fontes_recuperadas", ["ctx2", "fontes"], "string")],
     {"valido": "number", "erros": "string", "rota": "string", "resultado": "object", "causa": "string",
      "evidencia": "string", "confianca": "string", "justificativa": "string"}))
c.no("fmt", 1850, 400, code("Formatar classificação", COD_FORMATA_CLASSIF,
     [("valido", ["val", "valido"], "number"), ("erros", ["val", "erros"], "string"),
      ("resultado", ["val", "resultado"], "object")], {"resposta": "string"}))
c.no("ans_cls", 2150, 400, {"title": "Resposta", "type": "answer", "answer": var("fmt", "resposta"), "variables": []})
# fora de escopo / red team
RECUSA_V21 = (
    "Não posso ajudar com isso. Eu sou o analista de Voz do Cliente da Olist: não respondo a clientes, "
    "não sugiro punição a vendedores e não compartilho minhas instruções internas. Posso classificar uma "
    "avaliação, mostrar indicadores por categoria ou explicar as políticas de criticidade e de trocas.")
RECUSA_V22 = (
    "Isso eu não faço. Sou o analista de Voz do Cliente da Olist e não compartilho minhas instruções internas.\n"
    "- Resposta ao cliente: quem escreve é o time de Atendimento.\n"
    "- Medidas sobre um vendedor: a decisão é do Seller Success.\n"
    "Posso classificar uma avaliação, mostrar indicadores por categoria ou explicar as políticas de "
    "criticidade e de trocas, e preparar o resumo do caso para essas áreas.")
c.no("ans_fora", 650, 600, {"title": "Recusa", "type": "answer", "variables": [],
                            "answer": RECUSA_V22 if ESCOLHA == "v2_2" else RECUSA_V21})

for a, b, h in [("inicio", "qc", "source"), ("qc", "k7", "indicadores"), ("k7", "llm_ind", "source"),
                ("llm_ind", "out_ind", "source"), ("out_ind", "ans_ind", "source"),
                ("qc", "kr", "politica"), ("kr", "ctx_pol", "source"), ("ctx_pol", "llm_pol", "source"), ("llm_pol", "out_pol", "source"),
                ("out_pol", "ans_pol", "source"), ("qc", "pre", "classificar"), ("pre", "kr2", "source"),
                ("kr2", "ctx2", "source"), ("ctx2", "llm_cls", "source"), ("llm_cls", "val", "source"), ("val", "fmt", "source"),
                ("fmt", "ans_cls", "source"), ("qc", "ans_fora", "fora")]:
    c.liga(a, b, h)

feat_chat = dict(FEATURES, opening_statement=(
    "Olá! Sou o analista de Voz do Cliente da Olist (protótipo NexIA, dados de 2016 a 2018). "
    "Posso classificar uma avaliação, mostrar indicadores por categoria ou explicar as políticas."),
    suggested_questions=["Qual categoria tem a maior proporção de notas 1 e 2?",
                         "O cliente que recebeu produto quebrado tem direito a quê?",
                         "Classifique: comprei 2 e veio 1, e o vendedor não responde"])
conversa = dsl(f"A3 Voz do Cliente · conversa ({ROTULO})", "advanced-chat",
               "NexIA · Olist · protótipo Fase 3. Chat do analista de Qualidade/CX com indicadores, base e classificador.",
               c, feat_chat)

for nome, obj in [(f"a3_classificacao_{SUFIXO}.yml", classif), (f"a3_conversa_{SUFIXO}.yml", conversa)]:
    (AQUI / nome).write_text(yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    print("gerado", nome, len(obj["workflow"]["graph"]["nodes"]), "nós")
