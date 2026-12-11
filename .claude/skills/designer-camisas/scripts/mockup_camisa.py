#!/usr/bin/env python3
"""Gera mockup SVG de camiseta ou regata (abadá), frente e opcionalmente costas.

Exemplos:
  # Estampa localizada em camiseta preta
  python3 mockup_camisa.py --arte frente.svg --cor "#111111" --saida mockup.svg

  # Abadá full print, apresentação estilo campanha de evento (feed 4:5)
  python3 mockup_camisa.py --arte estampa.svg --modelo regata --fullprint \
      --fundo "#19E36B" --fundo-texto "ABADÁ" --titulo "BLOCO X 2026" \
      --rodape "SÁBADO · 14 DE FEVEREIRO" --formato feed --saida post.svg

A arte pode ser SVG, PNG ou JPG (é embutida em base64).
- Sem --fullprint: a arte é encaixada na área de impressão (--area).
- Com --fullprint: a arte cobre a peça inteira, recortada pela silhueta
  (ideal desenhar a arte num canvas 500x560 = proporção do molde).
"""
import argparse
import base64
import html
import mimetypes
import sys
from pathlib import Path

SHIRT_W, SHIRT_H = 500, 560  # ~1 cm = 10 px (tamanho M)

SILHUETAS = {
    "camiseta": {
        "corpo": "M170,20 C190,45 310,45 330,20 L420,55 L495,150 L430,195 L405,170 "
                 "L405,545 L95,545 L95,170 L70,195 L5,150 L80,55 Z",
        "gola_frente": "M170,20 C190,62 310,62 330,20 C310,45 190,45 170,20 Z",
        "gola_costas": "M170,20 C195,34 305,34 330,20 C305,27 195,27 170,20 Z",
    },
    "regata": {
        "corpo": "M140,15 L192,15 C205,115 295,115 308,15 L360,15 "
                 "C362,95 392,145 430,170 L430,545 L70,545 L70,170 C108,145 138,95 140,15 Z",
        "gola_frente": "M192,15 C205,115 295,115 308,15 L300,15 C288,100 212,100 200,15 Z",
        "gola_costas": "M192,15 C210,55 290,55 308,15 L300,15 C285,45 215,45 200,15 Z",
    },
    "polo": {
        "corpo": "M170,20 C190,45 310,45 330,20 L420,55 L495,150 L430,195 L405,170 "
                 "L405,545 L95,545 L95,170 L70,195 L5,150 L80,55 Z",
        "gola_frente": "M170,20 C190,45 310,45 330,20 Z",
        "gola_costas": "M168,14 C195,30 305,30 332,14 L332,30 C305,44 195,44 168,30 Z",
        # gola de colarinho + carcela com botões (desenhados por cima da arte)
        "extras_frente": "colarinho",
    },
    "babylook": {
        "corpo": "M180,25 C200,48 300,48 320,25 L395,55 L445,120 L400,150 L385,135 "
                 "C370,220 362,265 378,330 C390,420 400,490 400,545 L100,545 "
                 "C100,490 110,420 122,330 C138,265 130,220 115,135 L100,150 L55,120 L105,55 Z",
        "gola_frente": "M180,25 C200,66 300,66 320,25 C300,48 200,48 180,25 Z",
        "gola_costas": "M180,25 C205,38 295,38 320,25 C295,31 205,31 180,25 Z",
    },
    "manga-longa": {
        "corpo": "M170,20 C190,45 310,45 330,20 L420,55 C455,140 480,300 495,470 L445,478 "
                 "C430,340 418,260 405,195 L405,545 L95,545 L95,195 C82,260 70,340 55,478 "
                 "L5,470 C20,300 45,140 80,55 Z",
        "gola_frente": "M170,20 C190,62 310,62 330,20 C310,45 190,45 170,20 Z",
        "gola_costas": "M170,20 C195,34 305,34 330,20 C305,27 195,27 170,20 Z",
    },
    "oversized": {
        "corpo": "M165,20 C188,45 312,45 335,20 L440,45 L500,205 L425,228 L415,195 "
                 "L420,555 L80,555 L85,195 L75,228 L0,205 L60,45 Z",
        "gola_frente": "M165,20 C188,64 312,64 335,20 C312,45 188,45 165,20 Z",
        "gola_costas": "M165,20 C192,35 308,35 335,20 C308,28 192,28 165,20 Z",
    },
}

AREAS = {
    "full": (110, 100, 280, 350),
    "a4": (145, 100, 210, 297),
    "medio": (150, 100, 200, 200),
    "peito": (285, 110, 90, 90),
}
AREA_COSTAS = (110, 110, 280, 380)

# nomes de fonte com espaço precisam de aspas no SVG
FONTE = "'Lilita One','Arial Black','Inter Black',Impact,sans-serif"

FORMATOS = {"feed": (1080, 1350), "story": (1080, 1920)}


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def embed(path: Path) -> str:
    mime = "image/svg+xml" if path.suffix.lower() == ".svg" else (mimetypes.guess_type(path.name)[0] or "image/png")
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def peca(uid: str, x: float, y: float, escala: float, modelo: str, cor: str, arte: Path | None,
         area, costas: bool, fullprint: bool, legenda: str) -> str:
    s = SILHUETAS[modelo]
    corpo = s["corpo"]
    gola = s["gola_costas" if costas else "gola_frente"]
    escuro = luminance(cor) < 0.5
    p = [f'<g transform="translate({x},{y}) scale({escala})">']
    p.append(f'<defs><clipPath id="clip{uid}"><path d="{corpo}"/></clipPath>'
             f'<linearGradient id="vol{uid}" x1="0" x2="1">'
             f'<stop offset="0" stop-color="#000" stop-opacity=".28"/>'
             f'<stop offset=".18" stop-color="#000" stop-opacity=".05"/>'
             f'<stop offset=".5" stop-color="#fff" stop-opacity=".07"/>'
             f'<stop offset=".82" stop-color="#000" stop-opacity=".05"/>'
             f'<stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient>'
             f'<filter id="sh{uid}" x="-20%" y="-20%" width="140%" height="140%">'
             f'<feDropShadow dx="0" dy="14" stdDeviation="14" flood-opacity=".35"/></filter></defs>')
    p.append(f'<path d="{corpo}" fill="{cor}" filter="url(#sh{uid})"/>')
    if arte:
        if fullprint:
            p.append(f'<image href="{embed(arte)}" x="0" y="0" width="{SHIRT_W}" height="{SHIRT_H}" '
                     f'preserveAspectRatio="xMidYMid slice" clip-path="url(#clip{uid})"/>')
        else:
            ax, ay, aw, ah = area
            p.append(f'<image href="{embed(arte)}" x="{ax}" y="{ay}" width="{aw}" height="{ah}" '
                     f'preserveAspectRatio="xMidYMin meet" clip-path="url(#clip{uid})"/>')
    # volume, dobras e gola
    p.append(f'<path d="{corpo}" fill="url(#vol{uid})"/>')
    p.append(f'<g clip-path="url(#clip{uid})" fill="none" stroke="#000" stroke-opacity=".10" stroke-width="6">'
             f'<path d="M150,300 C200,320 250,310 300,330"/><path d="M180,470 C230,455 300,480 350,460"/></g>')
    p.append(f'<path d="{gola}" fill="{"#ffffff" if escuro and not fullprint else "#000000"}" opacity=".18"/>')
    if s.get("extras_frente") == "colarinho" and not costas:
        sombra = "#000000"
        p.append(f'<rect x="238" y="40" width="24" height="115" fill="{cor}" stroke="{sombra}" stroke-opacity=".25" stroke-width="2"/>')
        for by in (70, 100, 130):
            p.append(f'<circle cx="250" cy="{by}" r="5" fill="#f4f4f4" stroke="{sombra}" stroke-opacity=".35" stroke-width="1.5"/>')
        p.append(f'<path d="M168,14 L250,48 L212,100 L160,40 Z" fill="{cor}" stroke="{sombra}" stroke-opacity=".3" stroke-width="2"/>'
                 f'<path d="M332,14 L250,48 L288,100 L340,40 Z" fill="{cor}" stroke="{sombra}" stroke-opacity=".3" stroke-width="2"/>'
                 f'<path d="M168,14 L250,48 L212,100 L160,40 Z M332,14 L250,48 L288,100 L340,40 Z" fill="#000" opacity=".08"/>')
        # punhos de ribana nas mangas
        p.append(f'<path d="M5,150 L70,195 L64,204 L0,160 Z M495,150 L430,195 L436,204 L500,160 Z" fill="#000" opacity=".15"/>')
    if legenda:
        p.append(f'<text x="{SHIRT_W/2}" y="{SHIRT_H + 34}" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" '
                 f'font-size="16" font-weight="700" letter-spacing="3" fill="#00000088">{legenda}</text>')
    p.append("</g>")
    return "\n".join(p)


def texto_fundo(txt: str, W: int, H: int, cor_fundo: str) -> str:
    """Tipografia gigante em contorno, repetida e cortada pelas bordas."""
    if not txt:
        return ""
    traço = "#000000" if luminance(cor_fundo) > 0.35 else "#ffffff"
    t = html.escape(txt.upper())
    tam = int(W / max(len(txt), 3) * 1.55)
    linhas = []
    y = tam * 0.85
    while y < H + tam:
        linhas.append(f'<text x="{W/2}" y="{y:.0f}" text-anchor="middle">{t}</text>')
        y += tam * 0.95
    return (f'<g font-family="Bungee,{FONTE}" font-size="{tam}" font-weight="900" '
            f'fill="none" stroke="{traço}" stroke-opacity=".16" stroke-width="5">' + "".join(linhas) + "</g>")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arte", required=True, type=Path, help="Arte da frente (svg/png/jpg)")
    ap.add_argument("--costas", type=Path, help="Arte das costas (opcional)")
    ap.add_argument("--modelo", default="camiseta", choices=SILHUETAS.keys())
    ap.add_argument("--fullprint", action="store_true", help="Arte cobre a peça inteira (sublimação total)")
    ap.add_argument("--cor", default="#ffffff", help="Cor do tecido (HEX)")
    ap.add_argument("--area", default="a4", choices=AREAS.keys(), help="Área da frente (sem --fullprint)")
    ap.add_argument("--fundo", default="#F2F2F2", help="Cor de fundo da apresentação")
    ap.add_argument("--fundo-texto", default="", help="Palavra gigante em contorno no fundo (ex.: DOMINGO)")
    ap.add_argument("--titulo", default="", help="Texto no topo")
    ap.add_argument("--rodape", default="", help="Texto em destaque embaixo (ex.: SÁBADO · 14 DE FEVEREIRO)")
    ap.add_argument("--formato", default="livre", choices=["livre", *FORMATOS.keys()],
                    help="livre = ajusta às peças; feed = 1080x1350; story = 1080x1920")
    ap.add_argument("--saida", default="mockup.svg", type=Path)
    a = ap.parse_args()

    for f in [a.arte, a.costas]:
        if f and not f.exists():
            print(f"Arquivo não encontrado: {f}", file=sys.stderr)
            return 1

    n = 2 if a.costas else 1
    if a.formato == "livre":
        escala = 1.0
        W = int(60 + n * (SHIRT_W + 60))
        H = SHIRT_H + 160 + (60 if a.rodape else 0)
    else:
        W, H = FORMATOS[a.formato]
        escala = min((W - 80) / (n * SHIRT_W + (n - 1) * 40), (H * 0.62) / SHIRT_H)
    pw = SHIRT_W * escala
    total = n * pw + (n - 1) * 40 * escala
    x0 = (W - total) / 2
    y0 = (H - SHIRT_H * escala) / 2 - (10 if a.formato == "livre" else H * 0.02)
    leg = n > 1
    pecas = [peca("f", x0, y0, escala, a.modelo, a.cor, a.arte, AREAS[a.area], False, a.fullprint,
                  "FRENTE" if leg else "")]
    if a.costas:
        pecas.append(peca("c", x0 + pw + 40 * escala, y0, escala, a.modelo, a.cor, a.costas, AREA_COSTAS, True,
                          a.fullprint, "COSTAS"))

    claro = luminance(a.fundo) > 0.55
    cor_txt = "#1a1a1a" if claro else "#ffffff"
    k = W / 1080
    topo = (f'<text x="{W/2}" y="{70*k:.0f}" text-anchor="middle" font-family="{FONTE}" '
            f'font-size="{46*k:.0f}" fill="{cor_txt}">{html.escape(a.titulo)}</text>') if a.titulo else ""
    rod = ""
    if a.rodape:
        partes = [x.strip() for x in a.rodape.split("·")]
        rod = (f'<text x="{W/2}" y="{H - 110*k:.0f}" text-anchor="middle" font-family="{FONTE}" '
               f'font-size="{78*k:.0f}" fill="{cor_txt}">{html.escape(partes[0])}</text>')
        if len(partes) > 1:
            rod += (f'<text x="{W/2}" y="{H - 62*k:.0f}" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" '
                    f'font-size="{28*k:.0f}" font-weight="700" letter-spacing="{6*k:.0f}" fill="{cor_txt}">'
                    f'{html.escape(" · ".join(partes[1:]))}</text>')
    halo = (f'<circle cx="{W/2}" cy="{y0 + SHIRT_H*escala*0.48:.0f}" r="{min(W, H)*0.40:.0f}" fill="#ffffff" opacity=".10"/>'
            f'<circle cx="{W/2}" cy="{y0 + SHIRT_H*escala*0.48:.0f}" r="{min(W, H)*0.30:.0f}" fill="none" '
            f'stroke="#ffffff" stroke-opacity=".18" stroke-width="{10*k:.0f}" stroke-dasharray="{30*k:.0f} {18*k:.0f}"/>') \
        if a.formato != "livre" else ""

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
           f'<rect width="100%" height="100%" fill="{a.fundo}"/>\n'
           f'{texto_fundo(a.fundo_texto, W, H, a.fundo)}\n{halo}\n{topo}\n' + "\n".join(pecas) + f"\n{rod}\n</svg>\n")
    a.saida.write_text(svg, encoding="utf-8")
    print(f"Mockup salvo em {a.saida} ({W}x{H})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
