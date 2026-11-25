#!/usr/bin/env python3
"""Gera um mockup SVG de camiseta (frente e, opcionalmente, costas) com a arte aplicada.

Uso:
  python3 mockup_camisa.py --arte frente.svg --cor "#111111" --saida mockup.svg \
      [--costas costas.svg] [--titulo "Projeto"] [--area full|a4|medio|peito]

A arte pode ser SVG, PNG ou JPG. Ela é embutida (base64) e encaixada,
mantendo a proporção, na área de impressão escolhida.
"""
import argparse
import base64
import mimetypes
import sys
from pathlib import Path

# Canvas de cada camisa: 500 x 560 px. Escala ~ 1 cm = 10 px (camisa M ~ 50 cm de largura no tronco).
SHIRT_W, SHIRT_H = 500, 560

SHIRT_PATH = (
    "M170,20 C190,45 310,45 330,20 L420,55 L495,150 L430,195 L405,170 "
    "L405,545 L95,545 L95,170 L70,195 L5,150 L80,55 Z"
)
COLLAR_FRONT = "M170,20 C190,60 310,60 330,20 C310,45 190,45 170,20 Z"
COLLAR_BACK = "M170,20 C195,32 305,32 330,20 C305,26 195,26 170,20 Z"

# Áreas (x, y, w, h) em px — baseadas na tabela de references/tecnicas-estampa.md
AREAS = {
    "full": (110, 100, 280, 350),
    "a4": (145, 100, 210, 297),
    "medio": (150, 100, 200, 200),
    "peito": (285, 110, 90, 90),
}
AREA_COSTAS = (110, 110, 280, 380)


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def embed(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    if path.suffix.lower() == ".svg":
        mime = "image/svg+xml"
    data = base64.b64encode(path.read_bytes()).decode()
    return f"data:{mime};base64,{data}"


def shirt(offset_x: int, color: str, art: Path | None, area, back: bool, label: str) -> str:
    dark = luminance(color) < 0.5
    stroke = "#ffffff22" if dark else "#00000022"
    shade = "#000000" if not dark else "#ffffff"
    parts = [f'<g transform="translate({offset_x},40)">']
    parts.append(f'<path d="{SHIRT_PATH}" fill="{color}" stroke="{stroke}" stroke-width="2"/>')
    # sombras suaves para dar volume
    parts.append(
        f'<path d="M95,170 L95,545 L130,545 L130,190 Z" fill="{shade}" opacity="0.05"/>'
        f'<path d="M405,170 L405,545 L370,545 L370,190 Z" fill="{shade}" opacity="0.05"/>'
    )
    parts.append(f'<path d="{COLLAR_BACK if back else COLLAR_FRONT}" fill="{shade}" opacity="0.15"/>')
    if art:
        x, y, w, h = area
        parts.append(
            f'<image href="{embed(art)}" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'preserveAspectRatio="xMidYMin meet"/>'
        )
    parts.append(
        f'<text x="{SHIRT_W/2}" y="{SHIRT_H + 30}" text-anchor="middle" '
        f'font-family="Inter, Arial, sans-serif" font-size="16" fill="#555">{label}</text>'
    )
    parts.append("</g>")
    return "\n".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arte", required=True, type=Path, help="Arte da frente (svg/png/jpg)")
    ap.add_argument("--costas", type=Path, help="Arte das costas (opcional)")
    ap.add_argument("--cor", default="#111111", help="Cor do tecido em HEX")
    ap.add_argument("--area", default="a4", choices=AREAS.keys(), help="Área da frente")
    ap.add_argument("--titulo", default="", help="Título exibido no topo")
    ap.add_argument("--fundo", default="#F2F2F2", help="Cor de fundo do mockup")
    ap.add_argument("--saida", default="mockup.svg", type=Path)
    a = ap.parse_args()

    for p in [a.arte, a.costas]:
        if p and not p.exists():
            print(f"Arquivo não encontrado: {p}", file=sys.stderr)
            return 1

    n = 2 if a.costas else 1
    width = 60 + n * (SHIRT_W + 60)
    height = SHIRT_H + 140
    body = [shirt(60, a.cor, a.arte, AREAS[a.area], False, "FRENTE")]
    if a.costas:
        body.append(shirt(60 + SHIRT_W + 60, a.cor, a.costas, AREA_COSTAS, True, "COSTAS"))

    title = (
        f'<text x="{width/2}" y="30" text-anchor="middle" font-family="Inter, Arial, sans-serif" '
        f'font-size="22" font-weight="700" fill="#222">{a.titulo}</text>' if a.titulo else ""
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        f'<rect width="100%" height="100%" fill="{a.fundo}"/>\n{title}\n' + "\n".join(body) + "\n</svg>\n"
    )
    a.saida.write_text(svg, encoding="utf-8")
    print(f"Mockup salvo em {a.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
