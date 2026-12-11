#!/usr/bin/env python3
"""Gera os arquivos de SUBLIMAÇÃO TOTAL por tamanho: um SVG em tamanho real (mm) para
cada peça do molde (frente, costas, manga E, manga D), com sangria e linha de corte.

Exemplo:
  python3 moldes_sublimacao.py --frente estampa.svg --costas costas.svg \
      --grade P,M,G,GG --modelo camiseta --saida moldes/ --projeto BLOCO_ALPHA

Depois exporte para PNG na resolução da estamparia:
  node exportar_png.js moldes/BLOCO_ALPHA_M_frente.svg --dpi 150

Como funciona:
- A arte (canvas 500x560 do gerador, ou qualquer arte vertical) é ajustada a cada
  tamanho SEM distorcer, presa no topo: o logo mantém a proporção da gola em todos os
  tamanhos. As sobras laterais são cortadas, então mantenha textos e logos a ~60 px
  das bordas laterais do canvas.
- A arte cobre o molde + sangria (padrão 3 cm). A linha de corte (magenta)
  fica numa camada própria; a estamparia pode ocultá-la antes de imprimir.
- A zona de segurança (4 cm das costuras) aparece só na prévia (--guias).

As medidas são uma grade média brasileira. CONFIRA COM A TABELA DA CONFECÇÃO
antes de produzir: cada fornecedor tem a sua (use --tabela para passar a sua).
"""
import argparse
import base64
import json
import mimetypes
import re
import sys
from pathlib import Path

# largura do painel (= 2 x meio-peito) e comprimento, em cm
TABELAS = {
    "camiseta": {"PP": (48, 68), "P": (50, 70), "M": (53, 72), "G": (56, 74), "GG": (59, 76),
                 "XG": (62, 78), "XGG": (65, 80)},
    "regata":   {"PP": (46, 68), "P": (48, 70), "M": (51, 72), "G": (54, 74), "GG": (57, 76),
                 "XG": (60, 78), "XGG": (63, 80)},
    "babylook": {"PP": (40, 56), "P": (42, 58), "M": (44, 60), "G": (46, 62), "GG": (48, 64), "XG": (50, 66)},
    "infantil": {"2": (32, 42), "4": (35, 46), "6": (38, 50), "8": (40, 54), "10": (42, 57),
                 "12": (44, 60), "14": (46, 63)},
}


def arte_elemento(path: Path, w: float, h: float, alinh: str) -> str:
    """Elemento que cobre (w x h) com a arte, sem distorcer.
    SVG entra embutido como <svg> aninhado: navegadores ignoram o 'slice' de um
    <image> que aponta para SVG, e a arte não cobriria o painel inteiro."""
    if isinstance(path, str):  # cor lisa
        return f'<rect x="0" y="0" width="{w:.1f}" height="{h:.1f}" fill="{path}"/>'
    if path.suffix.lower() == ".svg":
        txt = re.sub(r"<\?xml[^>]*\?>|<!DOCTYPE[^>]*>", "", path.read_text(encoding="utf-8")).strip()
        m = re.search(r"<svg\b[^>]*>", txt)
        raiz = m.group(0)
        vb = re.search(r'viewBox="([^"]+)"', raiz)
        if not vb:
            ww = re.search(r'\swidth="([\d.]+)', raiz)
            hh = re.search(r'\sheight="([\d.]+)', raiz)
            if not (ww and hh):
                raise SystemExit(f"{path}: SVG sem viewBox nem width/height")
            vbx = f' viewBox="0 0 {ww.group(1)} {hh.group(1)}"'
        else:
            vbx = ""
        nova = re.sub(r'\s(width|height|x|y|preserveAspectRatio)="[^"]*"', "", raiz)
        nova = nova[:-1].rstrip("/") + f'{vbx} x="0" y="0" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="{alinh}" overflow="hidden">'
        return txt.replace(raiz, nova, 1)
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    href = f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"
    return f'<image href="{href}" x="0" y="0" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="{alinh}"/>'


def corpo(W, L, modelo, costas):
    """Contorno do painel do corpo em mm (origem no canto sup. esquerdo)."""
    k = W / 530.0  # proporção em relação ao M (530 mm)
    pesc = 85 * k                       # meia largura do decote
    dec = (25 if costas else 90) * k    # profundidade do decote
    queda = 40 * k                      # caimento do ombro
    cava = 220 * k * (L / 720)          # altura da cava
    c = W / 2
    if modelo == "regata":
        pesc, dec = 105 * k, (60 if costas else 150) * k
        alca = 60 * k
        x_ombro = c - pesc - alca
        cava = 270 * k * (L / 720)
        return (f"M{x_ombro:.1f},0 L{c-pesc:.1f},0 C{c-pesc*0.9:.1f},{dec*0.9:.1f} {c+pesc*0.9:.1f},{dec*0.9:.1f} {c+pesc:.1f},0 "
                f"L{W-x_ombro:.1f},0 C{W-x_ombro+5*k:.1f},{cava*0.55:.1f} {W-15*k:.1f},{cava*0.9:.1f} {W:.1f},{cava:.1f} "
                f"L{W:.1f},{L:.1f} L0,{L:.1f} L0,{cava:.1f} C{15*k:.1f},{cava*0.9:.1f} {x_ombro-5*k:.1f},{cava*0.55:.1f} {x_ombro:.1f},0 Z")
    x_ombro = 35 * k
    return (f"M{x_ombro:.1f},{queda:.1f} L{c-pesc:.1f},0 C{c-pesc*0.8:.1f},{dec:.1f} {c+pesc*0.8:.1f},{dec:.1f} {c+pesc:.1f},0 "
            f"L{W-x_ombro:.1f},{queda:.1f} C{W-x_ombro+5*k:.1f},{cava*0.6:.1f} {W-20*k:.1f},{cava*0.85:.1f} {W:.1f},{cava:.1f} "
            f"L{W:.1f},{L:.1f} L0,{L:.1f} L0,{cava:.1f} C{20*k:.1f},{cava*0.85:.1f} {x_ombro-5*k:.1f},{cava*0.6:.1f} {x_ombro:.1f},{queda:.1f} Z")


def manga(W, modelo):
    """Contorno da manga curta em mm. Retorna (path, largura, altura)."""
    k = W / 530.0
    larg, alt, copa, boca = 420 * k, 210 * k, 95 * k, 330 * k
    if modelo == "babylook":
        larg, alt, copa, boca = 380 * k, 130 * k, 85 * k, 330 * k
    m = (larg - boca) / 2
    d = (f"M0,{copa:.1f} C{larg*0.2:.1f},{copa*0.2:.1f} {larg*0.35:.1f},0 {larg/2:.1f},0 "
         f"C{larg*0.65:.1f},0 {larg*0.8:.1f},{copa*0.2:.1f} {larg:.1f},{copa:.1f} "
         f"L{larg-m:.1f},{alt:.1f} L{m:.1f},{alt:.1f} Z")
    return d, larg, alt


def painel_svg(contorno, w, h, arte, sangria, ancora_topo, rotulo, guias, espelhar=False):
    """SVG em tamanho real (mm). A arte cobre painel + sangria sem distorcer
    (corta as sobras); no corpo fica presa no topo para o logo manter a distância da gola."""
    S = sangria
    tw, th = w + 2 * S, h + 2 * S
    alinh = "xMidYMin slice" if ancora_topo else "xMidYMid slice"
    flip = f' transform="translate({tw:.1f},0) scale(-1,1)"' if espelhar else ""
    g = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw:.1f}mm" height="{th:.1f}mm" viewBox="0 0 {tw:.1f} {th:.1f}">',
         f'<title>{rotulo}</title>',
         f'<g id="arte"{flip}>{arte_elemento(arte, tw, th, alinh)}</g>',
         f'<g id="corte" transform="translate({S},{S})"><path d="{contorno}" fill="none" stroke="#FF00FF" stroke-width="1"/></g>',
         f'<text id="rotulo" x="{S}" y="{th - S/3:.1f}" font-family="Arial, sans-serif" font-size="{max(S/3, 6):.1f}" '
         f'fill="#FF00FF">{rotulo}</text>']
    if guias:
        g.append(f'<g id="guias" transform="translate({S},{S})"><clipPath id="cp"><path d="{contorno}"/></clipPath>'
                 f'<path d="{contorno}" fill="none" stroke="#00B7FF" stroke-width="80" stroke-opacity=".35" clip-path="url(#cp)"/></g>')
    g.append("</svg>\n")
    return "\n".join(g)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frente", required=True, type=Path)
    ap.add_argument("--costas", type=Path, help="Padrão: a mesma arte da frente")
    ap.add_argument("--manga", type=Path, help="Padronagem das mangas (ex.: --padrao-saida do gerador). "
                    "Sem ela, as mangas saem na cor de fundo da arte")
    ap.add_argument("--cor-manga", help="Cor lisa das mangas (HEX), se não houver --manga")
    ap.add_argument("--espelhar-manga", action="store_true", help="Espelha a arte na manga direita (só para padrões sem texto)")
    ap.add_argument("--modelo", default="camiseta", choices=TABELAS.keys())
    ap.add_argument("--grade", default="P,M,G,GG", help="Tamanhos separados por vírgula")
    ap.add_argument("--tabela", type=Path, help='JSON próprio: {"M": [53, 72], ...} (largura, comprimento em cm)')
    ap.add_argument("--sangria", type=float, default=3.0, help="Sangria em cm (padrão 3)")
    ap.add_argument("--projeto", default="PROJETO", help="Prefixo dos arquivos")
    ap.add_argument("--guias", action="store_true", help="Mostra a zona de segurança de 4 cm (só prévia)")
    ap.add_argument("--saida", default="moldes", type=Path)
    a = ap.parse_args()

    tabela = json.loads(a.tabela.read_text()) if a.tabela else TABELAS[a.modelo]
    for f in [a.frente, a.costas, a.manga]:
        if f and not f.exists():
            print(f"Arquivo não encontrado: {f}", file=sys.stderr)
            return 1
    a.saida.mkdir(parents=True, exist_ok=True)
    hf = a.frente
    hc = a.costas or hf
    hm = a.manga
    cor_manga = a.cor_manga
    if not hm and not cor_manga:
        cor_manga = "#FFFFFF"
        if hf.suffix.lower() == ".svg":
            m = re.search(r'<rect[^>]*fill="(#[0-9A-Fa-f]{3,8})"', hf.read_text(encoding="utf-8"))
            if m:
                cor_manga = m.group(1)
        print(f"Aviso: sem --manga; mangas na cor lisa {cor_manga}. Para padronagem, use --manga.")
    S = a.sangria * 10
    feitos = []
    for t in [x.strip() for x in a.grade.split(",") if x.strip()]:
        if t not in tabela:
            print(f"Tamanho {t} não está na tabela de {a.modelo}: {', '.join(tabela)}", file=sys.stderr)
            return 1
        Wc, Lc = tabela[t]
        W, L = Wc * 10, Lc * 10
        base = f"{a.projeto}_{t}"
        pecas = [("frente", corpo(W, L, a.modelo, False), W, L, hf, True, False),
                 ("costas", corpo(W, L, a.modelo, True), W, L, hc, True, False)]
        if a.modelo not in ("regata",):
            dm, mw, mh = manga(W, a.modelo)
            pecas += [("manga-E", dm, mw, mh, hm or cor_manga, False, False),
                      ("manga-D", dm, mw, mh, hm or cor_manga, False, a.espelhar_manga)]
        for nome, d, w, h, href, topo, esp in pecas:
            rot = f"{base} · {nome.upper()} · {w/10:.1f} x {h/10:.1f} cm · sangria {a.sangria:g} cm"
            arq = a.saida / f"{base}_{nome}.svg"
            arq.write_text(painel_svg(d, w, h, href, S, topo, rot, a.guias, esp), encoding="utf-8")
            feitos.append(arq.name)
    print(f"{len(feitos)} arquivos em {a.saida}/")
    for f in feitos:
        print("  ", f)
    print("Próximo passo: node exportar_png.js <arquivo.svg> --dpi 150  (sublimação: 150 dpi mínimo)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
