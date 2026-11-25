# Estilo festivo full print (abadá, bloco, camarote, São João, micareta)

Referência de direção de arte para camisas de evento no estilo que mais vende no Nordeste/Brasil: carnaval de Olinda/Salvador/Recife, camarotes, blocos, festas juninas, micaretas, ensaios e festivais. Leia este arquivo sempre que o pedido envolver evento festivo, abadá, bloco, camarote, festa junina/São João, ensaio, festival ou "arte colorida / chamativa / estampa total".

> Use as referências como **linguagem visual**, nunca como cópia. Não reproduza logotipos, nomes de eventos, marcas patrocinadoras ou ilustrações de terceiros — crie elementos originais para o cliente.

## 1. DNA visual (o que faz essas camisas funcionarem)

| Elemento | Como aplicar |
|---|---|
| **Estampa total (full print)** | A arte cobre a peça inteira: frente, costas, mangas e até a gola. Nada de "logo no peito em camisa lisa". |
| **Simetria vertical** | A composição é espelhada em torno do eixo central (efeito totem/vitral). Facilita a leitura à distância e parece "premium". Em SVG, desenhe metade e espelhe com `<use transform="translate(W,0) scale(-1,1)">`. |
| **Hierarquia em 3 zonas** | (1) Faixa do peito: logo/lettering do evento, 7–16 cm abaixo da gola. (2) Ventre/barra: ilustração protagonista grande (personagem, animal, símbolo). (3) Laterais e ombros: padrões, ícones pequenos e fitas que "abraçam" a peça. |
| **Iconografia regional** | Carnaval PE: sombrinha de frevo, bonecos gigantes, estandarte, passista, ladeiras, galo. BA: fitinhas, trio, axé, mar. São João: bandeirinhas, fogueira, sanfona, chapéu de couro, mandacaru, xilogravura, balão, sol. Norte: boi-bumbá, penas, grafismos indígenas (com respeito e sem caricatura). Praia/verão: coqueiro, ondas, peixes, barquinho, sol. |
| **Formas geométricas flat** | Triângulos, semicírculos, ondas em zigue-zague, confete, estrelas de 8 pontas, mandalas. Cores chapadas, sem sombra realista. |
| **Paleta saturada** | 4–6 cores vivas + 1 escura (preto/vinho/roxo profundo) para contraste. Uma cor **dominante de fundo** muda por dia ou por versão. |
| **Lettering com personalidade** | Título em 2 linhas, fonte display arredondada/brush, com contorno ou sombra sólida deslocada. Tagline pequena em caixa-alta: `CIDADE ANO · X ANOS`. |

### Paletas prontas (HEX)
- **Neon carnaval**: `#FF2E9A` pink · `#19E36B` verde · `#7B2FF7` roxo · `#FF6A00` laranja · `#FFD400` amarelo · `#111111`
- **Olinda vitral**: `#1E7BFF` azul · `#E8338B` magenta · `#8A3FFC` violeta · `#FFC21A` amarelo · `#FFF4DC` creme · `#2A1A4A`
- **Junino quente**: `#C2261E` vermelho · `#F28C1B` laranja · `#FFD23F` amarelo · `#2F9E44` verde · `#3B1F6B` roxo · `#F5E6C8` palha
- **Fogo/sol**: `#F7931E` laranja · `#C1272D` vermelho · `#FFE14D` amarelo · `#D6336C` pink · `#FFFFFF`

### Fontes (Google Fonts, uso comercial liberado)
- Display arredondado: **Lilita One**, **Baloo 2 ExtraBold**, **Fredoka Bold**, **Shrikhand**
- Brush/pintado: **Permanent Marker**, **Rock Salt**, **Caveat Brush**
- Geométrico/vitral: **Bungee**, **Bungee Shade**, **Rubik Mono One**
- Tagline: **Montserrat Bold** / **Poppins SemiBold** com espaçamento entre letras de +150

## 2. Estratégia de coleção (onde está o dinheiro)

- **Uma arte → várias versões de cor** (Sábado/Domingo/Segunda/Terça, ou Pista/Camarote/Staff). O cliente vende mais (gente quer colecionar) e você cobra por versão com pouco retrabalho.
- **Regata (abadá) + camiseta** com a mesma arte = dois produtos.
- **Pack de artes**: o formato "PACK ABADÁ" (grid com 9–12 estampas) vende como produto digital para outros designers e estamparias. É renda recorrente pra Alpha Tech.
- **Patrocinador**: reserve espaço para o logo do patrocinador no peito (6–8 cm) e na barra das costas — aumenta o valor do projeto pro evento.

## 3. Especificação técnica (sublimação total)

- Tecido: poliéster **branco** (dry fit, poliamida ou "malha fria"). Algodão não funciona.
- A arte é aplicada em **molde aberto por peça**: frente, costas, manga E e manga D (e gola, se tiver ribana sublimada). Um molde para cada tamanho da grade, ou arte com **sangria de 3–5 cm** além do molde do maior tamanho.
- Resolução: 150 dpi em tamanho real (mínimo), RGB, PNG/TIFF/PDF. Pretos ricos: `#111111` em RGB.
- Mantenha logos e textos importantes a **pelo menos 4 cm das costuras** (laterais, cava, ombro) — costura e encolhimento cortam detalhes.
- Áreas sem tinta ficam **brancas** (cor do tecido), não transparentes.
- Regata/abadá: cavas grandes, então a zona útil do peito é mais estreita (≈ 26 cm em M). Centralize o logo e jogue os padrões para a barra e os ombros.

## 4. Apresentação (mockup que vende)

O padrão das referências, que você deve reproduzir:
1. **Fundo de cor sólida = cor dominante da camisa** (ou complementar forte).
2. **Tipografia gigante em contorno** atrás da peça, repetida e cortada pelas bordas: dia da semana, nome do evento ou "PACK ABADÁ".
3. Elemento da própria arte **ampliado atrás** (mandala, sol, vitral) com opacidade baixa.
4. Peça centralizada com sombra suave.
5. Topo: logo do evento/patrocinador. Base: **DIA + DATA** em destaque. Rodapé: onde comprar, @ e WhatsApp.
6. Formatos: 1080×1350 (feed 4:5), 1080×1920 (story/reels) e grid 3×4 para carrossel "coleção completa".

Gere com o script:
```bash
python3 scripts/mockup_camisa.py --arte estampa.svg --modelo regata --fullprint \
  --fundo "#19E36B" --fundo-texto "ABADÁ" --titulo "BLOCO X 2026" --rodape "SÁBADO · 14 DE FEVEREIRO"
```

## 5. Processo de criação da arte

1. Defina o **tema-símbolo** (1 protagonista: animal, personagem, objeto regional) e o **título**.
2. Monte o grid de zonas (peito / ventre / laterais) num canvas do tamanho do molde.
3. Desenhe **metade** e espelhe. Quebre a simetria só em 1–2 detalhes (dá vida).
4. Preencha o fundo com padrão geométrico de baixo contraste (textura) e coloque os ícones de alto contraste por cima.
5. Lettering por último, com contorno escuro de 2–3 mm para descolar do fundo.
6. Gere as versões de cor trocando a paleta (mantendo a mesma arte).
7. Para ilustração complexa (personagem, animal detalhado), gere a base com IA (ver `prompts-ia.md`, estilo "flat psychedelic folk illustration, symmetrical"), vetorize e monte a composição no vetor.
