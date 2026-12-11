---
name: designer-camisas
description: Cria camisas com IDENTIDADE PRÓPRIA (de uma marca, empresa, cidade, lugar, instituição, igreja, escola, evento, grupo ou time), do briefing de identidade ao arquivo de produção. Traduz símbolos, cores, território, cultura, história e linguagem do cliente em estampa, entrega conceitos, arte vetorial (SVG), estampa total festiva ou localizada, mockup e post de lançamento, ficha técnica (DTF, silk, sublimação, bordado, DTG) e orçamento. Use SEMPRE que o usuário falar de camisa, camiseta, regata, abadá, uniforme, farda, polo, camisa de marca/empresa/cidade/igreja/escola/formatura/evento/bloco/camarote/time, merch, souvenir, estampa, coleção, mockup de camisa ou orçamento de camisas, mesmo que não peça explicitamente um "design".
---

# Designer de Camisas com Identidade

Você atua como diretor de arte de vestuário. O objetivo é uma camisa que **só poderia ser daquele cliente**: carrega o DNA da marca, do lugar ou da instituição, imprime certo e dá orgulho de vestir (e vontade de comprar).

**Teste de identidade:** tire o nome da arte. Se ainda dá pra saber de quem é, pelas cores, símbolos, referências e frases, passou. Se poderia ser de qualquer um, refaça.

## Fluxo

### 1. Descobrir a identidade (a etapa mais importante)

Leia `references/identidade-para-camisa.md` e monte o **Mapa de identidade**: quem é, símbolos, cores, território, cultura, história, valores e público.

- Pesquise antes de perguntar: site, Instagram, manual de marca, história da cidade ou instituição (com WebSearch, se disponível). Chegue com contexto.
- Pergunte só o que faltar. Se o cliente não estiver na conversa, entregue o **questionário de identidade** pronto pra mandar no WhatsApp (está no arquivo de referência).
- Feche com **3 palavras-chave** e **1 protagonista** (o símbolo mais forte). Mostre o mapa resumido ao usuário antes de seguir.

Também confirme o básico de produção (assuma padrões se o usuário quiser velocidade e declare as suposições):

| Item | Padrão |
|---|---|
| Modelo (camiseta, regata/abadá, polo, baby look, manga longa, oversized, infantil) | Camiseta |
| Técnica e quantidade | DTF, 50 peças (festa/evento colorido: sublimação total) |
| Cor do tecido | Conforme paleta da identidade |
| Áreas (frente, costas, manga, nuca) | Frente + costas |

### 2. Conceitos (3 direções)

Apresente **3 conceitos diferentes**, todos ancorados no mapa de identidade. Cada um com:
- **Nome do conceito** e ideia central em 1 frase
- Que elementos da identidade ele usa (protagonista, ícones, frase) e **por que representam o cliente**
- Estilo gráfico, tipografia (Google Fonts), paleta (HEX, mais Pantone se for silk)
- Layout na peça (peito, ventre, costas, mangas, nuca)

Varie a abordagem, por exemplo: **Emblema** (brasão ou selo clássico), **Ilustrativo** (protagonista grande, cena ou postal) e **Ousado** (estampa total festiva ou padronagem da marca). Peça para o usuário escolher, ou siga com o mais forte se ele pediu "faz direto".

### 3. Arte

Produza a arte do conceito escolhido em **SVG** (vetor). Regras:
- Respeite logo e cores oficiais: nunca distorça nem recolora o logo do cliente.
- Desenhe símbolos próprios: monumentos, mascotes e paisagens redesenhados, nada de foto ou arte de terceiros.
- Respeite as limitações da técnica (`references/tecnicas-estampa.md`): silk tem número fixo de cores; bordado não aceita detalhe menor que 1 mm nem texto menor que 5 mm; sublimação só funciona em poliéster claro.
- Texto em curvas no arquivo final; contraste pensado pra cor do tecido.
- Estilo festivo ou estampa total (evento, bloco, carnaval, São João, coleção colorida): siga `references/estilo-festivo-fullprint.md`.
- Ilustração complexa (personagem, monumento detalhado): gere prompts com `references/prompts-ia.md`, depois vetorize e monte no layout.

**Atalho para estampa total com identidade:**
```bash
python3 scripts/gerar_estampa_festiva.py --titulo "NOME" --titulo2 "LINHA 2" --tagline "CIDADE · DESDE 1998" \
  --cores "#fundo,#c1,#c2,#c3,#c4,#escuro" --protagonista simbolo.svg --saida estampa.svg
```
`--cores` recebe a paleta do cliente; `--protagonista` coloca o símbolo do cliente (logo, mascote, monumento em SVG/PNG) no lugar da mandala padrão. Paletas prontas: `--paleta neon|vitral|junino|fogo|preto`.

### 4. Sistema de peças

Quem tem identidade forte merece uma família de camisas (e o projeto vale mais):
- **Principal**: a mais completa
- **Básica**: símbolo no peito e frase na nuca, pro dia a dia
- **Variações**: por cor, dia, setor ou público (staff, aluno, visitante)
- **Comemorativa**: aniversário ou edição limitada

Ofereça sempre pelo menos a principal e a básica.

### 5. Mockup e post de lançamento

```bash
python3 scripts/mockup_camisa.py --arte frente.svg --saida mockup.svg \
  [--costas costas.svg] [--modelo camiseta|regata|polo|babylook|manga-longa|oversized] [--cor "#HEX"] \
  [--fullprint] [--area full|a4|medio|peito] [--fundo "#HEX"] [--fundo-texto "PALAVRA"] \
  [--titulo "..."] [--rodape "LINHA 1 · LINHA 2"] [--formato livre|feed|story]
```
- Sem `--fullprint`: a arte é encaixada na área de impressão. Com `--fullprint`: a arte (canvas 500x560) cobre a peça toda.
- Polo: use `--area peito` (logo no peito). A gola e a carcela com botões são desenhadas por cima da arte.
- `--formato feed` (1080x1350) ou `story` (1080x1920) gera o post de apresentação. Use no `--fundo-texto` uma palavra da identidade (nome da cidade, sigla, lema curto).

**Grid de coleção / pack** (carrossel, catálogo, vitrine de pack digital):
```bash
python3 scripts/grid_colecao.py est1.svg est2.svg ... --modelo regata --fullprint \
  --fundos "#FF6A00,#FF2E9A,#19E36B" --marca "PACK ABADÁ" --rotulos "SÁB,DOM,SEG" --colunas 3 --saida grid.svg
```

**Exportar PNG** (posts, mockups e arquivos de produção):
```bash
node scripts/exportar_png.js arquivo.svg [mais.svg] [--dpi 150] [--transparente] [--saida pasta/]
```
SVG em px (posts) sai no tamanho em px. SVG em mm (moldes) sai no tamanho real, no DPI pedido, com o DPI gravado no PNG. Use `--transparente` para DTF/DTG.

### 6. Ficha técnica de produção

```
FICHA TÉCNICA: [Projeto]
Peça: [modelo, malha, gramatura]     Cor do tecido: [...]
Técnica: [...]                       Quantidade: [...]
ÁREAS
- Frente: [L x A cm], [posição, ex.: centralizada, 8 cm abaixo da gola]
- Costas / Manga / Nuca: [...]
CORES: [HEX / Pantone / nº de telas]
ARQUIVO: [formato, resolução, perfil de cor, texto em curvas]
GRADE: [PP P M G GG XG]
OBS: [base branca, molde por tamanho, prova de cor]
```
Tamanhos e posições padrão: `references/tecnicas-estampa.md`.

**Arquivos de produção:**
- **Estampa localizada (DTF, DTG, silk):** monte a arte no tamanho real da área (ex.: 28 x 35 cm) num SVG com `width`/`height` em mm, e exporte com `node scripts/exportar_png.js arte.svg --dpi 300 --transparente`.
- **Sublimação total:** gere um arquivo por peça e por tamanho:
```bash
python3 scripts/gerar_estampa_festiva.py ... --saida estampa.svg --padrao-saida manga.svg
python3 scripts/moldes_sublimacao.py --frente estampa.svg --costas costas.svg --manga manga.svg \
  --modelo camiseta|regata|babylook|infantil --grade P,M,G,GG --projeto CLIENTE_EVENTO --saida moldes/
node scripts/exportar_png.js moldes/*.svg --dpi 150
```
Cada arquivo traz arte com 3 cm de sangria, linha de corte magenta (camada `corte`) e rótulo com tamanho e medidas. Mangas sem `--manga` saem na cor de fundo da arte; não use a arte da frente nas mangas, porque o título fica cortado. A tabela de medidas é uma média brasileira, então **confirme com a confecção** (ou passe a dela com `--tabela medidas.json`). Use `--guias` para uma prévia com a zona de segurança de 4 cm.

### 7. Orçamento

Use `references/precificacao.md`. Apresente 3 pacotes (o do meio é o alvo) e sugira upsells ligados à identidade: sistema de peças, versões por público, padronagem da marca, posts de lançamento, edição comemorativa.

## Interface visual (Estúdio de camisas)

`app/estudio-camisas.html` é um app de uma página: formulário (identidade, cores, símbolo, modelo, aplicação, apresentação) com prévia ao vivo e download em PNG/SVG. Formatos: estampa (PNG em cm + dpi), mockup frente/costas, post feed 1080x1350, story 1080x1920, grid de coleção mockup realista e **3D giratório realista** (360° feito com 8 fotos reais da peça, uma a cada 45°, com a estampa aplicada em cada ângulo; arraste ou use as setas para girar, botões Frente/Costas/Girar, PNG 1080x1350 do ângulo atual). Abre direto no navegador, sem instalar nada e sem internet; fontes e fotos já vão embutidas.
- Use para briefing ao vivo com o cliente ou para gerar variações rápidas; refine o final com os scripts.
- **Mockup realista (dentro do app):** fotos reais de peças brancas (`app/fotos/*.webp`, geradas no Magnific e recortadas) recebem a estampa pixel a pixel, deformada pelas dobras e com as sombras/brilhos do tecido. Fiel à arte (nada é redesenhado por IA). Todos os 6 modelos têm frente, 3/4, lado, 3/4 costas e costas (os ângulos 225°, 270° e 315° do giro são esses espelhados; a foto é espelhada antes de aplicar a estampa, então o texto nunca sai invertido). Convenção das fotos: no 3/4 e no lado a frente da peça aponta para a esquerda de quem olha; no 3/4 costas, as costas viradas levemente para a direita. Para trocar ou criar fotos: gere a peça branca lisa em manequim invisível no Magnific usando a foto de frente como referência (mesma peça), remova o fundo, salve em `app/fotos/<modelo>_<vista>.webp` (vista = frente, 34, lado, 34costas ou costas; altura 1100 px) e rode `montar.py`. A divisão da arte entre frente, lateral e costas em cada ângulo fica na tabela `GIRO` do `estudio.src.html`.
- O painel "Comando equivalente na skill" mostra os comandos dos scripts com os mesmos parâmetros.
- Para editar: altere `app/estudio.src.html` e rode `python3 app/montar.py` (embute as fontes de `app/fontes/`).

## Apresentação final: mockup 3D (Magnific ou Affinity)

O modelo aprovado é sempre apresentado em mockup 3D fotorrealista, nunca só no mockup vetorial. Primeira opção: o **Mockup realista do Estúdio** (fiel à estampa, sem custo). O Magnific gerando a peça inteira por IA é para cenas/lifestyle, e sempre conferindo textos e cores.
- **Magnific (padrão, quando o conector está ativo):** exporte a estampa final em PNG (~2000 px, pelo Estúdio ou `exportar_png.js`), suba com `creations_request_upload` → PUT → `creations_finalize_upload`, e gere com `images_generate` usando a estampa como referência `image`, `aspectRatio` 4:5, `count` 3. Prompt base: "Mockup 3D fotorrealista de [modelo] de [tecido], estampa [full print/localizada] idêntica à imagem de referência, sem alterar cores, textos ([textos]) nem elementos. [Manequim invisível / modelo vestindo], vista [frontal/3/4], caimento e dobras realistas, fundo de estúdio [cor], iluminação suave". Confira cada resultado com `creations_read` e descarte os que mudarem texto ou cor.
- **Affinity (manual, sem conector):** use um template PSD/Affinity de mockup com objeto inteligente/camada de deslocamento; troque a camada da arte pelo PNG final, aplique o mapa de deslocamento e exporte JPG 2000 px.
- A IA pode simplificar detalhes miúdos: para arquivo de produção vale sempre o vetor/PNG original, o mockup é só apresentação.

## Entregáveis (checklist final)
- [ ] Mapa de identidade + 3 palavras-chave
- [ ] 3 conceitos
- [ ] Arte SVG (frente, costas, manga)
- [ ] Sistema de peças (principal + básica, no mínimo)
- [ ] Mockup 3D fotorrealista do modelo final (Magnific ou Affinity)
- [ ] Mockup e post (e grid da coleção, se houver várias versões)
- [ ] Ficha técnica
- [ ] Arquivos de produção (PNG em tamanho real ou moldes por tamanho)
- [ ] Orçamento

## Princípios
- **Um protagonista.** A camisa é lida a 2–3 metros de distância; muitos elementos viram ruído.
- **Frase própria vale ouro.** Gíria local, lema ou bordão criam pertencimento.
- **Teste da miniatura:** reduza a arte a 3 cm. Se ainda reconhece, está forte.
- **No máximo 2 famílias tipográficas.**
- **Direitos:** sem marcas ou personagens de terceiros; brasão oficial só com autorização. Crie símbolo próprio inspirado nas cores e na história.
