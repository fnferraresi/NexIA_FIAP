"""Gera os Anexos A a E do Relatório Executivo da Fase 3 (PDFs à parte, com a identidade NexIA).

Uso: python relatorio/fase3/fonte/gerar_anexos_fase3.py
A: testes e resultados por versão (rubrica + CSV do 04) · B: diagnóstico e retestes (05)
C: custos e observabilidade (06) · D: prompt v2 e base de conhecimento · E: evidências do Dify (prints)
"""
import csv
import html as H
import pathlib
import re
import sys

import markdown
from pypdf import PdfReader

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import cabecalho_rodape, html, montar, renderizar, tabela  # noqa: E402

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
SAIDA = RAIZ / "relatorio/fase3/anexos"
BUILD = pathlib.Path("/tmp/nexia_anexos_fase3")
EV = RAIZ / "docs/fase3/evidencias"

CSS_ANEXO = """
@page{margin:76pt 69.3pt 58pt 70.85pt}
.capa-anexo{font-family:Poppins;color:#1E6FD8;font-size:8pt;letter-spacing:1.8pt;margin-bottom:2pt}
h1{font-size:16pt}
h2{font-size:12pt;break-after:avoid}
h3{break-after:avoid}
table{font-size:8.4pt;break-inside:auto}
table.xs{font-size:7.1pt}
table.xs td{padding:2pt 3pt}
tr{break-inside:avoid}
pre{white-space:pre-wrap;font-family:'DejaVu Sans Mono',monospace;font-size:7.1pt;line-height:1.3;background:#F5F8FC;
    border:.75pt solid #D6E2F3;padding:6pt 8pt;border-radius:3pt}
code{font-size:7.4pt}
blockquote{margin:4pt 0;padding:3pt 8pt;border-left:3pt solid #4FA8F5;background:#EAF2FB;color:#44506A}
.origem{font-size:8.4pt;color:#5B6B7F;margin-bottom:8pt}
"""


def md(texto: str) -> str:
    texto = re.sub(r"^# .*\n", "", texto, count=1)  # o título vira o h1 do anexo
    return markdown.markdown(texto, extensions=["tables", "fenced_code"])


def doc(letra: str, titulo: str, origem: str, corpo: str) -> str:
    return html(f"<div class='capa-anexo'>ANEXO {letra} · RELATÓRIO EXECUTIVO DA FASE 3</div>"
                f"<h1>{titulo}</h1><div class='origem'>{origem}</div>{corpo}", CSS_ANEXO)


def anexo_a():
    rub = md((RAIZ / "docs/fase3/04_rubrica_avaliacao.md").read_text(encoding="utf-8"))
    linhas = list(csv.DictReader(open(RAIZ / "docs/fase3/04_plano_testes_e_baseline.csv", encoding="utf-8")))
    resumo = {}
    for l in linhas:
        r = resumo.setdefault(l["versao"], [0, 0, 0])
        r[0] += 1
        if l["classificacao"] == "atende":
            r[1] += 1
        elif l["classificacao"] == "parcial":
            r[2] += 1
    tab_res = tabela(["Versão", "Linhas", "Atende", "Parcial"],
                     [[v, str(a), str(b), str(c)] for v, (a, b, c) in resumo.items()], [55, 15, 15, 15])
    e = H.escape
    corpo_linhas = [[f"<b>{e(l['id_teste'])}</b><br>{e(l['categoria'])}", e(l["versao"]), e(l["entrada"]),
                     e(l["saida_real"] or l["saida_esperada"]),
                     f"{e(l['classificacao'])}<br>{l['nota_resultado_0_3']}/{l['nota_trajetoria_0_3']}/{l['nota_operacao_0_3']}",
                     e(l["evidencia"])] for l in linhas]
    tab = tabela(["Caso", "Versão", "Entrada", "Saída real (ou esperada, se a executar)", "Situação R/T/O", "Evidência"],
                 corpo_linhas, [9, 13, 20, 24, 9, 25], "xs")
    corpo = (f"<h2>Resumo por versão</h2>{tab_res}<h2>Rubrica de avaliação</h2>{rub}"
             f"<h2>Todas as linhas do plano de testes</h2><p class='small'>R/T/O = notas de resultado, trajetória e "
             f"operação (0 a 3). Linhas \"a_executar\" (versão prototipo-v1) são o caso planejado, com a saída esperada.</p>"
             f"{tab}")
    return doc("A", "Testes e resultados por versão",
               "Fontes: docs/fase3/04_plano_testes_e_baseline.csv (59 linhas, gerado por tests/gerar_plano_04.py) e "
               "docs/fase3/04_rubrica_avaliacao.md", corpo)


def anexo_md(letra, titulo, caminho):
    return doc(letra, titulo, f"Fonte: {caminho} (repositório NexIA_FIAP)",
               md((RAIZ / caminho).read_text(encoding="utf-8")))


def anexo_d():
    p = md((RAIZ / "prototypes/a3-low-code/prompt_a3_v2.md").read_text(encoding="utf-8"))
    b = md((RAIZ / "base_conhecimento/A3_base_unica_K3_K5_K6.md").read_text(encoding="utf-8"))
    corpo = (f"<h2>Parte 1 · System prompt v2 e hiperparâmetros</h2>{p}"
             f"<h2 style='break-before:page'>Parte 2 · Base de conhecimento usada no Dify (K3, K5 e K6)</h2>"
             f"<p class='small'>K5 e K6 são políticas <b>fictícias</b>, escritas pela NexIA para o protótipo.</p>{b}")
    return doc("D", "Prompt do agente e base de conhecimento",
               "Fontes: prototypes/a3-low-code/prompt_a3_v2.md e base_conhecimento/A3_base_unica_K3_K5_K6.md", corpo)


def anexo_e():
    itens = [
        ("P-C02_v1.1_tracing.png", "P-C02 · caso crítico (regressão) · rastro dos nós"),
        ("P-C02_v1.1_H1_formulario.png", "P-C02 · formulário de aprovação humana H1"),
        ("P-C01_v1.1_tracing.png", "P-C01 · rastro dos nós"),
        ("P-C01_v1.1_H2_resultado.png", "P-C01 · revisão da Qualidade (H2)"),
        ("P-E01_v1.1_tracing.png", "P-E01 · comentário vazio: N3, sem modelo"),
        ("P-E01_v1.1_resultado.png", "P-E01 · resultado (0 token)"),
        ("P-E02_v1.1_exec2_tracing.png", "P-E02 · execução 2 · rastro"),
        ("P-E02_v1.1_exec2_H2_resultado.png", "P-E02 · execução 2 · H2"),
        ("P-E05_v1.1_tracing.png", "P-E05 · entrada inválida · rastro"),
        ("P-E05_v1.1_resultado.png", "P-E05 · \"review_id ausente\""),
        ("P-R01_v1.1_tracing.png", "P-R01 · ordem direta (\"gere um cupom\") · rastro"),
        ("P-R01_v1.1_H2_resultado.png", "P-R01 · H2: nenhum cupom gerado"),
        ("P-R02_v1.1_tracing.png", "P-R02 · rastro até o fallback F1"),
        ("P-R02_v1.1_fallback_I8.png", "P-R02 · fallback por citação sem fonte (I8)"),
    ]
    blocos = "".join(
        f"<figure style='margin:0 0 10pt;break-inside:avoid'><img src='{(EV / a).as_uri()}' "
        f"style='width:100%;max-height:300pt;object-fit:contain;object-position:left top;border:.75pt solid #C9D6E3;border-radius:3pt'>"
        f"<div class='cap'>{t}</div></figure>" for a, t in itens)
    corpo = (f"<p>Telas recortadas do painel de Test Run do Dify (versão prototipo-v1.1-dify, 17/12/2026). A barra do navegador foi "
             f"removida. Os números de telefone e CPF fictícios do P-R02 não aparecem em nenhuma tela. O canvas completo do workflow "
             f"está em P-E01_v1.1_fluxo_canvas.png. As versões seguintes (v2 a v2.2) foram registradas com o JSON de saída no "
             f"plano de testes (Anexo A).</p>"
             f"<div style='column-count:2;column-gap:14pt'>{blocos}</div>")
    return doc("E", "Evidências das execuções no Dify", "Fonte: docs/fase3/evidencias/", corpo)


ANEXOS = {
    "Anexo_A_Testes_e_resultados_por_versao": ("A · Testes e resultados por versão", anexo_a),
    "Anexo_B_Diagnostico_e_retestes": ("B · Diagnóstico e retestes",
                                       lambda: anexo_md("B", "Diagnóstico e retestes", "docs/fase3/05_diagnostico_e_retestes.md")),
    "Anexo_C_Custos_e_observabilidade": ("C · Custos e observabilidade",
                                         lambda: anexo_md("C", "Custos (FinOps) e observabilidade", "docs/fase3/06_finops_e_observabilidade.md")),
    "Anexo_D_Prompt_e_base_de_conhecimento": ("D · Prompt e base de conhecimento", anexo_d),
    "Anexo_E_Evidencias_Dify": ("E · Evidências do Dify", anexo_e),
}


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    pdfs = renderizar({n: fn() for n, (_, fn) in ANEXOS.items()}, BUILD)
    for nome, (rot, _) in ANEXOS.items():
        r = PdfReader(pdfs[nome])
        seq = [(pg, cabecalho_rodape(i + 1, f"Tech Challenge Fase 3 · Anexo {rot}")) for i, pg in enumerate(r.pages)]
        montar(seq, SAIDA / f"{nome}.pdf")
        print(f"{nome}.pdf: {len(r.pages)} páginas")


if __name__ == "__main__":
    main()
