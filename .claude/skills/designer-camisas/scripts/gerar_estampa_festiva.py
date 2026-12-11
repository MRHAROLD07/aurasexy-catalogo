#!/usr/bin/env python3
"""Gera uma BASE de estampa full print no estilo festivo (abadá/bloco/camarote/São João).

Composição simétrica em 3 zonas (ombros/peito com título, ventre com mandala-sol,
laterais com colunas geométricas) num canvas 500x560 (proporção do molde M).
É um ponto de partida: refine, troque ícones e personalize no vetor.

Exemplo:
  python3 gerar_estampa_festiva.py --titulo "ALPHA" --titulo2 "FOLIA" \
      --tagline "RECIFE 2026 · 1ª EDIÇÃO" --paleta neon --saida estampa_neon.svg

Paletas: neon, vitral, junino, fogo  (ou --cores "#bg,#c1,#c2,#c3,#c4,#escuro")
"""
import argparse
import base64
import mimetypes
import html
import math
import random
import sys
from pathlib import Path

PALETAS = {
    # fundo, cor1, cor2, cor3, cor4, escuro
    "neon":   ["#7B2FF7", "#FF2E9A", "#19E36B", "#FFD400", "#FF6A00", "#1A0B3D"],
    "vitral": ["#1E7BFF", "#E8338B", "#8A3FFC", "#FFC21A", "#FFF4DC", "#2A1A4A"],
    "junino": ["#C2261E", "#F28C1B", "#FFD23F", "#2F9E44", "#3B1F6B", "#2B0F0A"],
    "fogo":   ["#F7931E", "#C1272D", "#FFE14D", "#D6336C", "#FFFFFF", "#5A0F14"],
    "preto":  ["#111111", "#FF6A00", "#2EC4F1", "#FFD400", "#19E36B", "#000000"],
}
W, H, CX = 500, 560, 250


def estrela(cx, cy, r1, r2, n=8, rot=0):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n + rot
        pts.append(f"{cx + r * math.sin(a):.1f},{cy - r * math.cos(a):.1f}")
    return " ".join(pts)


def onda(x0, x1, y, amp, passo):
    d = f"M{x0},{y}"
    x, up = x0, True
    while x < x1:
        d += f" Q{x + passo/2},{y - amp if up else y + amp} {x + passo},{y}"
        x += passo
        up = not up
    return d


def gerar(titulo, titulo2, tagline, cores, seed, protagonista=None, so_padrao=False):
    bg, c1, c2, c3, c4, dk = cores
    rnd = random.Random(seed)
    meio = []  # elementos da metade esquerda (serão espelhados)

    # textura de confete (baixo contraste)
    for _ in range(70):
        x, y = rnd.uniform(0, CX), rnd.uniform(0, H)
        c = rnd.choice([c1, c2, c3, c4])
        if rnd.random() < .5:
            meio.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(2,5):.1f}" fill="{c}" opacity=".35"/>')
        else:
            s = rnd.uniform(5, 10)
            meio.append(f'<path d="M{x:.0f},{y:.0f} l{s:.0f},{s*1.6:.0f} l{-2*s:.0f},0 Z" fill="{c}" opacity=".3"/>')

    # faixa dos ombros: ondas
    for i, c in enumerate([c1, c3, c2]):
        meio.append(f'<path d="{onda(0, CX, 70 + i*16, 7, 22)}" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round"/>')

    # coluna lateral: triângulos + semicírculos + losangos
    y = 150
    formas = ["tri", "semi", "los", "tri", "semi", "tri", "los"]
    for i, f in enumerate(formas):
        c = [c1, c3, c2, c4][i % 4]
        if f == "tri":
            meio.append(f'<path d="M60,{y} l22,44 l-44,0 Z" fill="{c}"/>')
        elif f == "semi":
            meio.append(f'<path d="M38,{y+40} a22,22 0 0 1 44,0 Z" fill="{c}"/>')
        else:
            meio.append(f'<path d="M60,{y} l20,22 l-20,22 l-20,-22 Z" fill="{c}"/>')
        y += 56

    # ícone lateral: folha/coqueiro estilizado
    for k in range(5):
        a = -70 + k * 35
        meio.append(f'<path d="M125,250 q{30*math.cos(math.radians(a)):.0f},{-30+20*math.sin(math.radians(a)):.0f} '
                    f'{55*math.cos(math.radians(a)):.0f},{10+40*math.sin(math.radians(a)):.0f}" '
                    f'stroke="{c2}" stroke-width="9" fill="none" stroke-linecap="round"/>')
    meio.append(f'<path d="M125,250 L118,330" stroke="{c4}" stroke-width="8"/>')

    # barra: zigue-zague
    meio.append(f'<path d="{onda(0, CX, 530, 10, 18)}" stroke="{c4}" stroke-width="7" fill="none"/>')
    meio.append(f'<path d="{onda(0, CX, 548, 10, 18)}" stroke="{c1}" stroke-width="7" fill="none"/>')

    centro = []
    my = 410
    if protagonista:
        # símbolo do cliente (logo, mascote, monumento) sobre um medalhão na paleta
        mime = "image/svg+xml" if protagonista.suffix.lower() == ".svg" else (mimetypes.guess_type(protagonista.name)[0] or "image/png")
        href = f"data:{mime};base64,{base64.b64encode(protagonista.read_bytes()).decode()}"
        centro.append(f'<polygon points="{estrela(CX, my, 132, 112, 24)}" fill="{c3}"/>')
        centro.append(f'<circle cx="{CX}" cy="{my}" r="112" fill="{c4}" stroke="{dk}" stroke-width="6"/>')
        centro.append(f'<circle cx="{CX}" cy="{my}" r="98" fill="none" stroke="{dk}" stroke-width="2" stroke-dasharray="6 6"/>')
        centro.append(f'<image href="{href}" x="{CX-80}" y="{my-80}" width="160" height="160" preserveAspectRatio="xMidYMid meet"/>')
        protagonista = True
    # mandala-sol no ventre (padrão quando não há símbolo do cliente)
    if not protagonista:
        centro.append(f'<circle cx="{CX}" cy="{my}" r="128" fill="{dk}" opacity=".25"/>')
        centro.append(f'<polygon points="{estrela(CX, my, 125, 92, 16)}" fill="{c3}"/>')
        centro.append(f'<polygon points="{estrela(CX, my, 100, 70, 8, math.pi/8)}" fill="{c1}"/>')
        centro.append(f'<circle cx="{CX}" cy="{my}" r="62" fill="{c2}" stroke="{dk}" stroke-width="5"/>')
        for i in range(12):
            a = 2 * math.pi * i / 12
            centro.append(f'<circle cx="{CX + 44*math.cos(a):.1f}" cy="{my + 44*math.sin(a):.1f}" r="7" fill="{c4}"/>')
        centro.append(f'<circle cx="{CX}" cy="{my}" r="26" fill="{c1}" stroke="{dk}" stroke-width="4"/>')
        centro.append(f'<polygon points="{estrela(CX, my, 18, 8, 8)}" fill="{c3}"/>')

    # título (peito)
    t1, t2, tg = (html.escape(x) for x in (titulo, titulo2, tagline))
    # nomes com espaço PRECISAM de aspas, senão o navegador cai na fonte serifada padrão
    fonte = "'Lilita One','Baloo 2','Arial Black','Inter Black',Impact,sans-serif"
    def letreiro(txt, y, tam, cor):
        return (f'<text x="{CX+4}" y="{y+5}" text-anchor="middle" font-family="{fonte}" font-size="{tam}" '
                f'font-weight="900" fill="{dk}">{txt}</text>'
                f'<text x="{CX}" y="{y}" text-anchor="middle" font-family="{fonte}" font-size="{tam}" font-weight="900" '
                f'fill="{cor}" stroke="{dk}" stroke-width="3" paint-order="stroke">{txt}</text>')
    centro.append(f'<rect x="{CX-150}" y="122" width="300" height="160" rx="26" fill="{dk}" opacity=".35"/>')
    if tg:
        centro.append(f'<text x="{CX}" y="150" text-anchor="middle" font-family="Montserrat, Arial, sans-serif" '
                      f'font-size="13" font-weight="800" letter-spacing="3" fill="#FFFFFF">{tg}</text>')
    centro.append(letreiro(t1, 205, 56, "#FFFFFF"))
    if t2:
        centro.append(letreiro(t2, 262, 56, c3))

    if so_padrao:  # padronagem para mangas/gola: só fundo, confete, ondas e colunas
        centro = []
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
            f'<rect width="{W}" height="{H}" fill="{bg}"/>\n'
            f'<g id="metade">{"".join(meio)}</g>\n'
            f'<use href="#metade" transform="translate({W},0) scale(-1,1)"/>\n'
            f'{"".join(centro)}\n</svg>\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--titulo2", default="")
    ap.add_argument("--tagline", default="")
    ap.add_argument("--paleta", default="neon", choices=PALETAS.keys())
    ap.add_argument("--cores", help="6 cores separadas por vírgula: fundo,c1,c2,c3,c4,escuro")
    ap.add_argument("--protagonista", type=Path, help="Símbolo do cliente (svg/png) no lugar da mandala")
    ap.add_argument("--padrao-saida", type=Path, help="Também salva a padronagem sem título/símbolo (para mangas)")
    ap.add_argument("--seed", type=int, default=7, help="Muda a distribuição do confete")
    ap.add_argument("--saida", default="estampa.svg", type=Path)
    a = ap.parse_args()
    cores = a.cores.split(",") if a.cores else PALETAS[a.paleta]
    if len(cores) != 6:
        print("--cores precisa de 6 valores", file=sys.stderr)
        return 1
    a.saida.write_text(gerar(a.titulo, a.titulo2, a.tagline, cores, a.seed, a.protagonista), encoding="utf-8")
    print(f"Estampa salva em {a.saida}")
    if a.padrao_saida:
        a.padrao_saida.write_text(gerar(a.titulo, a.titulo2, a.tagline, cores, a.seed, None, True), encoding="utf-8")
        print(f"Padronagem (mangas) salva em {a.padrao_saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
