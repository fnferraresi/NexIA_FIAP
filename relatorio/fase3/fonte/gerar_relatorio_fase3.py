"""Gera o Relatório Executivo da Fase 3 (40 páginas) a partir do PDF da Fase 2 (v2.1) e das páginas novas.

Uso: python relatorio/fase3/fonte/gerar_relatorio_fase3.py
Requer: Node com Playwright (Chromium), pypdf, reportlab e a fonte Carlito instalada.
"""
import pathlib
import sys

from pypdf import PdfReader

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import cabecalho_rodape, montar, renderizar, trocar_fase_rodape  # noqa: E402
import paginas_abertura as A  # noqa: E402
import paginas_fase3 as F  # noqa: E402

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
FASE2 = RAIZ / "relatorio/Relatorio_Executivo_Olist_Fase2_v2.1.pdf"
SAIDA = RAIZ / "relatorio/fase3/Relatorio_Executivo_Olist_Fase3.pdf"
BUILD = pathlib.Path("/tmp/nexia_relatorio_fase3")

# página do relatório -> conteúdo novo; as demais vêm da Fase 2 com o rodapé atualizado
NOVAS = {
    1: ("capa", A.capa), 2: ("sumario", A.sumario), 3: ("sumario_executivo", A.sumario_executivo),
    26: ("p26_8_5", A.pagina_8_5), 29: ("p29_secao_11", A.pagina_11),
    30: ("s12", F.secao_12), 31: ("s13a", F.secao_13a), 32: ("s13b", F.secao_13b),
    33: ("s14a", F.secao_14a), 34: ("s14b", F.secao_14b), 35: ("s15", F.secao_15),
    36: ("s16a", F.secao_16a), 37: ("s16b", F.secao_16b), 38: ("s17", F.secao_17),
    39: ("s18", F.secao_18), 40: ("s19", F.secao_19),
}


def main(so=None):
    alvo = {k: v for k, v in NOVAS.items() if so is None or v[0] in so}
    pdfs = renderizar({nome: fn() for nome, fn in alvo.values()}, BUILD)
    erros = []
    for nome, pdf in pdfs.items():
        n = len(PdfReader(pdf).pages)
        if n != 1:
            erros.append(f"{nome}: {n} páginas")
    if erros:
        raise SystemExit("Página não coube: " + "; ".join(erros))
    if so is not None:
        return
    fase2 = PdfReader(FASE2)
    seq = []
    for numero in range(1, 41):
        if numero in NOVAS:
            pg = PdfReader(BUILD / f"{NOVAS[numero][0]}.pdf").pages[0]
            seq.append((pg, None if numero == 1 else cabecalho_rodape(numero)))
        else:
            seq.append((fase2.pages[numero - 1], trocar_fase_rodape()))
    montar(seq, SAIDA)
    print(f"OK: {SAIDA} ({len(PdfReader(SAIDA).pages)} páginas)")


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
