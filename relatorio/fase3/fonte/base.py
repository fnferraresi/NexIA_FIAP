"""Estilo, renderização e cabeçalho/rodapé do relatório executivo NexIA (Fase 3).

As páginas novas são escritas em HTML, renderizadas pelo Chromium (render.js) e recebem por cima
o mesmo cabeçalho e rodapé das páginas herdadas do relatório da Fase 2 (posições e cores medidas no
PDF original): logo, "RELATÓRIO EXECUTIVO · OLIST INTELLIGENT MARKETPLACE", linhas azuis, rodapé
"NexIA · AI Consulting · Olist Intelligent Marketplace · Tech Challenge Fase 3" e número da página.
"""
from __future__ import annotations

import io
import pathlib
import subprocess

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

AQUI = pathlib.Path(__file__).resolve().parent
ASSETS = AQUI / "assets"
CARLITO = pathlib.Path("/usr/share/fonts/truetype/crosextra")

pdfmetrics.registerFont(TTFont("Poppins", str(ASSETS / "fonts/Poppins-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Poppins-Bold", str(ASSETS / "fonts/Poppins-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Carlito", str(CARLITO / "Carlito-Regular.ttf")))

W, H = 595.25, 842.0
AZUL_LINHA = Color(0.31, 0.659, 0.961)        # #4FA8F5
CINZA_CAB = Color(0.541, 0.608, 0.71)         # #8A9BB5
MARINHO = Color(0.0431, 0.106, 0.227)         # #0B1B3A
CINZA_RODAPE = Color(0.357, 0.42, 0.498)      # #5B6B7F
NUMERO = Color(0.149, 0.149, 0.149)           # #262626

GH = "https://github.com/fnferraresi/NexIA_FIAP/blob/main/"
GT = "https://github.com/fnferraresi/NexIA_FIAP/tree/main/"

CSS = """
@font-face{font-family:'Poppins';src:url('assets/fonts/Poppins-Regular.ttf');font-weight:400}
@font-face{font-family:'Poppins';src:url('assets/fonts/Poppins-SemiBold.ttf');font-weight:600}
@font-face{font-family:'Poppins';src:url('assets/fonts/Poppins-Bold.ttf');font-weight:700}
@page{size:595.25pt 842pt;margin:76pt 69.3pt 58pt 70.85pt}
*{box-sizing:border-box}
body{margin:0;font-family:Carlito,Calibri,sans-serif;font-size:10.5pt;line-height:1.27;color:#262626}
h1{font-size:17pt;color:#1F4E79;margin:0 0 7pt;font-weight:700;line-height:1.15}
h2{font-size:12pt;color:#1F4E79;margin:9pt 0 3pt;font-weight:700}
h3{font-size:10.5pt;color:#1F4E79;margin:7pt 0 2pt;font-weight:700}
p{margin:0 0 5pt}
ul,ol{margin:0 0 5pt 0;padding-left:15pt}
li{margin:0 0 2pt}
a{color:#1E6FD8;text-decoration:none}
table{border-collapse:collapse;width:100%;font-size:9pt;line-height:1.2;margin:2pt 0 6pt}
th{background:#1F4E79;color:#fff;text-align:left;padding:3pt 4.5pt;font-weight:700;vertical-align:bottom}
td{padding:2.6pt 4.5pt;border-bottom:.75pt solid #C9D6E3;vertical-align:top}
tr:nth-child(even) td{background:#F3F6FA}
table.sm{font-size:8.4pt}
.box{background:#EAF2FB;border-left:3pt solid #4FA8F5;padding:5pt 8pt;margin:4pt 0 7pt}
.box p:last-child,.box ul:last-child{margin-bottom:0}
.box .t{font-weight:700;color:#1F4E79;margin-bottom:2pt}
.warn{background:#FFF4C2;padding:0 2pt}
.kpis{display:flex;gap:7pt;margin:4pt 0 8pt}
.kpi{flex:1;border:.75pt solid #4FA8F5;border-radius:5pt;padding:5pt 7pt}
.kpi b{display:block;font-size:15pt;color:#1F4E79;line-height:1.1}
.kpi span{font-size:8.3pt;color:#44506A;line-height:1.15;display:block}
code,.mono{font-family:'DejaVu Sans Mono',monospace;font-size:7.6pt;color:#1F4E79}
.cap{font-size:8.2pt;color:#5B6B7F;margin:2pt 0 6pt}
.figs{display:flex;gap:9pt;align-items:flex-start}
.figs figure{margin:0;flex:1}
.figs img{width:100%;border:.75pt solid #C9D6E3;border-radius:3pt}
.two{display:flex;gap:12pt}.two>div{flex:1}
.ok{color:#1B7F3B;font-weight:700}.par{color:#B26B00;font-weight:700}
.small{font-size:8.6pt;color:#44506A}
"""


def html(corpo: str, extra_css: str = "") -> str:
    return (
        "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><style>"
        + CSS + extra_css + "</style></head><body>" + corpo + "</body></html>"
    )


def tabela(cab: list[str], linhas: list[list[str]], larg: list[int] | None = None, cls: str = "") -> str:
    col = "".join(f"<col style='width:{w}%'>" for w in larg) if larg else ""
    th = "".join(f"<th>{c}</th>" for c in cab)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)
    return f"<table class='{cls}'><colgroup>{col}</colgroup><tr>{th}</tr>{tr}</table>"


def link(caminho: str, texto: str | None = None, pasta: bool = False) -> str:
    url = (GT if pasta else GH) + caminho
    return f"<a href='{url}'>{texto or caminho}</a>"


def renderizar(paginas: dict[str, str], pasta: pathlib.Path) -> dict[str, pathlib.Path]:
    """Grava cada página como HTML em `pasta` e gera o PDF com o Chromium."""
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "assets").exists() or (pasta / "assets").symlink_to(ASSETS)
    arquivos = []
    for nome, conteudo in paginas.items():
        f = pasta / f"{nome}.html"
        f.write_text(conteudo, encoding="utf-8")
        arquivos.append(str(f))
    subprocess.run(["node", str(AQUI / "render.js"), *arquivos], check=True)
    return {n: pasta / f"{n}.pdf" for n in paginas}


def _overlay(desenho) -> PdfReader:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(W, H))
    desenho(c)
    c.save()
    buf.seek(0)
    return PdfReader(buf)


def cabecalho_rodape(numero: int | None, rodape_texto: str = "Olist Intelligent Marketplace · Tech Challenge Fase 3"):
    def desenho(c):
        c.drawImage(str(ASSETS / "logo.png"), 70.85, 786.75, 85.681, 26.9, mask="auto")
        c.setFont("Poppins", 7.5)
        c.setFillColor(CINZA_CAB)
        c.drawString(201.33, 786.72, "RELATÓRIO EXECUTIVO · OLIST INTELLIGENT MARKETPLACE")
        c.setFillColor(AZUL_LINHA)
        c.rect(69.275, 777.22, 456.7, 0.75, stroke=0, fill=1)
        c.rect(69.275, 44.025, 456.7, 0.75, stroke=0, fill=1)
        c.setFont("Poppins-Bold", 8.5)
        c.setFillColor(MARINHO)
        c.drawString(70.775, 28.25, "NexIA")
        c.setFont("Poppins", 8.5)
        c.setFillColor(CINZA_RODAPE)
        c.drawString(98.55, 28.25, "· AI Consulting")
        c.setFont("Poppins", 7.5)
        c.setFillColor(CINZA_CAB)
        c.drawString(199.58, 28.25, rodape_texto)
        if numero is not None:
            x = 199.58 + pdfmetrics.stringWidth(rodape_texto, "Poppins", 7.5) + 8.2
            c.setFont("Carlito", 9)
            c.setFillColor(NUMERO)
            c.drawString(max(x, 401.18), 28.25, str(numero))
    return _overlay(desenho).pages[0]


def trocar_fase_rodape():
    """Para as páginas herdadas: troca o '2' de 'Tech Challenge Fase 2' por '3'."""
    def desenho(c):
        c.setFillColor(white)
        c.rect(388.2, 26.0, 5.6, 9.5, stroke=0, fill=1)
        c.setFont("Poppins", 7.5)
        c.setFillColor(CINZA_CAB)
        c.drawString(388.68, 28.25, "3")
    return _overlay(desenho).pages[0]


def montar(sequencia, saida: pathlib.Path):
    """sequencia: lista de (pagina_pypdf, overlay_ou_None)."""
    w = PdfWriter()
    for pg, ov in sequencia:
        if ov is not None:
            pg.merge_page(ov)
        w.add_page(pg)
    w.add_metadata({"/Title": "Relatório Executivo · Olist Intelligent Marketplace · Fase 3",
                    "/Author": "NexIA · AI Consulting", "/Subject": "Tech Challenge Fase 3"})
    with open(saida, "wb") as f:
        w.write(f)
