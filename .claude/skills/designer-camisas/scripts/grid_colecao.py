#!/usr/bin/env python3
"""Monta o GRID DE COLEÇÃO (estilo "Pack"): várias estampas em mini-mockups, cada uma
num quadro de cor própria, para carrossel, catálogo ou vitrine de pack.

Exemplo (9 estampas, 3x3, feed 1080x1350):
  python3 grid_colecao.py est1.svg est2.svg ... est9.svg --modelo regata --fullprint \
      --fundos "#FF6A00,#FF2E9A,#FF6A00,#19E36B,#333333,#1E7BFF" --marca "PACK ABADÁ" \
      --rotulos "SÁB,DOM,SEG" --colunas 3 --saida grid.svg

- Os fundos se repetem se houver menos cores que estampas.
- --marca: palavra grande e apagada atrás de cada camisa (assinatura do pack/coleção).
- --rotulos: legenda pequena embaixo de cada camisa (dia, versão, setor), opcional.
- --formato: feed (1080x1350), quadrado (1080x1080) ou story (1080x1920).
"""
import argparse
import html
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mockup_camisa import SILHUETAS, SHIRT_W, SHIRT_H, AREAS, FONTE, luminance, peca  # noqa: E402

FORMATOS = {"feed": (1080, 1350), "quadrado": (1080, 1080), "story": (1080, 1920)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("estampas", nargs="+", type=Path)
    ap.add_argument("--modelo", default="camiseta", choices=SILHUETAS.keys())
    ap.add_argument("--fullprint", action="store_true")
    ap.add_argument("--cor", default="#ffffff", help="Cor do tecido (sem --fullprint)")
    ap.add_argument("--area", default="a4", choices=AREAS.keys())
    ap.add_argument("--fundos", default="#FF6A00,#FF2E9A,#19E36B,#1E7BFF,#7B2FF7,#333333")
    ap.add_argument("--marca", default="", help="Palavra apagada no fundo de cada quadro")
    ap.add_argument("--rotulos", default="", help="Legendas separadas por vírgula")
    ap.add_argument("--colunas", type=int, default=3)
    ap.add_argument("--formato", default="feed", choices=FORMATOS.keys())
    ap.add_argument("--saida", default="grid.svg", type=Path)
    a = ap.parse_args()

    for f in a.estampas:
        if not f.exists():
            print(f"Arquivo não encontrado: {f}", file=sys.stderr)
            return 1
    W, H = FORMATOS[a.formato]
    n = len(a.estampas)
    cols = max(1, min(a.colunas, n))
    rows = math.ceil(n / cols)
    cw, ch = W / cols, H / rows
    fundos = [c.strip() for c in a.fundos.split(",") if c.strip()]
    rotulos = [r.strip() for r in a.rotulos.split(",")] if a.rotulos else []
    escala = min(cw * 0.78 / SHIRT_W, ch * (0.74 if rotulos else 0.82) / SHIRT_H)

    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
    for i, est in enumerate(a.estampas):
        cx, cy = (i % cols) * cw, (i // cols) * ch
        fundo = fundos[i % len(fundos)]
        claro = luminance(fundo) > 0.55
        partes.append(f'<g><clipPath id="q{i}"><rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch:.1f}"/></clipPath>'
                      f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="{fundo}"/>')
        if a.marca:
            # assinatura do pack: palavras empilhadas, grandes e apagadas, saindo pela borda
            palavras = a.marca.upper().split()
            maior = max(len(p) for p in palavras)
            tam = min(cw / max(maior, 3) * 1.25, ch / (len(palavras) + 0.5))
            cor_m = "#000" if claro else "#fff"
            linhas = "".join(f'<tspan x="{cx + cw*0.04:.1f}" dy="{tam*0.92 if k else 0:.1f}">{html.escape(p)}</tspan>'
                             for k, p in enumerate(palavras))
            partes.append(f'<g clip-path="url(#q{i})"><text y="{cy + ch*0.30:.1f}" font-family="{FONTE}" font-size="{tam:.0f}" '
                          f'font-weight="900" fill="{cor_m}" opacity=".13" '
                          f'transform="rotate(-10 {cx + cw/2:.1f} {cy + ch/2:.1f})">{linhas}</text></g>')
        px = cx + (cw - SHIRT_W * escala) / 2
        py = cy + (ch - SHIRT_H * escala) / 2 - (ch * 0.04 if rotulos else 0)
        partes.append(peca(f"g{i}", px, py, escala, a.modelo, a.cor, est, AREAS[a.area], False, a.fullprint, ""))
        if i < len(rotulos) and rotulos[i]:
            partes.append(f'<text x="{cx + cw/2:.1f}" y="{cy + ch*0.95:.1f}" text-anchor="middle" font-family="{FONTE}" '
                          f'font-size="{ch*0.06:.0f}" fill="{"#1a1a1a" if claro else "#fff"}">{html.escape(rotulos[i])}</text>')
        partes.append("</g>")
    partes.append("</svg>\n")
    a.saida.write_text("\n".join(partes), encoding="utf-8")
    print(f"Grid salvo em {a.saida} ({W}x{H}, {cols}x{rows})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
