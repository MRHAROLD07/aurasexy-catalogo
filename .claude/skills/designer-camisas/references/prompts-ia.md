# Prompts para IA de imagem (estampas)

Use quando a arte pedir ilustração que não dá para fazer bem em SVG direto. Escreva o prompt em inglês (melhor resultado na maioria dos modelos) e explique em português o que ele faz.

## Estrutura

```
[assunto principal], [estilo de ilustração], [composição], [paleta limitada],
t-shirt graphic design, isolated on [plain white / transparent] background,
bold clean lines, high contrast, vector style, no mockup, no shirt, centered, print-ready
--no: photo background, gradients (se for silk), tiny details, watermark, text
```

Regras:
- Peça **"isolated on plain background"** e **"no mockup"** — senão a IA desenha a camisa.
- Para silk, limite a paleta: "limited palette of 3 colors: #hex, #hex, #hex".
- Evite pedir texto dentro da imagem; aplique a tipografia depois no SVG.
- Gere 4 variações, escolha 1, depois: remover fundo → vetorizar (ou upscale para 300 dpi) → montar no layout.

## Estilos que funcionam bem em camisa
- `vintage distressed illustration, retro 70s` — streetwear/retrô
- `bold line art, minimal, monoline` — minimalista
- `japanese ukiyo-e style` — coleção autoral
- `badge emblem, circular crest` — times, eventos, motoclubes
- `hand-drawn lettering style frame, ornaments` — igreja, formatura (texto entra depois)
- `cartoon mascot, thick outline, flat colors` — uniforme escolar, delivery, marcas divertidas

## Exemplo
Pedido: camisa de retiro de jovens, tema "Raízes", silk 2 cores em camisa off-white.

```
a tree with deep visible roots forming a circle, bold line art illustration,
centered emblem composition, limited palette of 2 colors: #1E3A2F and #C8A15A,
t-shirt graphic design, isolated on plain white background, high contrast,
vector style, no mockup, no shirt, no text, print-ready
```
