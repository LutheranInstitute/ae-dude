# æ dude

**El logo de Yael Méndez** — un letrero de neón azul: marco redondeado, la ligadura **æ** arriba y, debajo, un joven de perfil mirando a la izquierda, con sudadera. Aquí viven todas sus versiones: el video original, el clon vectorial, la versión de una sola línea (*Picasso line intelligence*) y la versión de neón viva (*neon live intelligence*), más íconos, favicon y las herramientas para reconstruirlo todo.

🌐 Galería: **https://lutheraninstitute.github.io/ae-dude/** · English: [README.en.md](README.en.md)

![las cuatro versiones](exports/review.png)

## Las versiones

| Versión | Qué es |
|---|---|
| **Original** | El clip del letrero de neón (296×400, 30 fps, ~6 s) y una toma fija limpia hecha alineando y apilando por mediana ~75 cuadros a 4×. |
| **Clon** (`clone/`) | Vector fiel: el tubo de neón trazado como trazos SVG de 13 px con extremos redondos sobre un lienzo de 1080×1460, agrupados en `frame`, `ae` y `figure`. Negro sobre transparente, y una variante blanca. |
| **Picasso line intelligence** (`picasso/`) | **Una sola línea continua** que recorre todo el dibujo: un recorrido de Euler por todos los trazos con **48 saltos de puente** donde la línea tiene que cruzar entre piezas separadas. Tinta negra sobre papel crema, con acentos azules de plano técnico, más una animación que la dibuja. |
| **Neon live intelligence** (`neon/`) | El letrero vuelve a encenderse: **ignición** por grupos (marco → æ → cara → cabello → sudadera, 0–2.5 s), luego **respiración** suave y un **pulso de pensamiento** que corre por la línea única; **el ciclo se repite desde 2.5 s** (bucle de 5.5 s). Como MP4/GIF y como HTML autónomo (SVG + JS, sin peticiones externas; clic para reencender; respeta *reduced motion*). |

## Archivos

| Ruta | Formato | Notas |
|---|---|---|
| `source/ae-dude-neon-original.mov` | HEVC 296×400, 6.07 s | video original |
| `source/ae-dude-median-still-4x.png` | PNG 1184×1600 | toma fija apilada por mediana |
| `clone/ae-logo-clone.svg` | SVG 1080×1460 | **archivo maestro** |
| `clone/ae-logo-clone-white.svg` | SVG | blanco sobre transparente, para fondos oscuros |
| `clone/ae-logo-clone.png` | PNG 1080×1460 transparente | |
| `clone/ae-logo-clone-overlay.png` | PNG | control de calidad: clon sobre el original |
| `picasso/ae-logo-picasso.svg` / `.png` | SVG / PNG 1080×1460, crema | una línea, 48 saltos |
| `picasso/ae-logo-picasso-draw.mp4` / `.gif` | 1080×1920, 6.5 s | la línea dibujándose |
| `neon/ae-logo-neon-live.html` | HTML autónomo | neón vivo en el navegador |
| `neon/ae-logo-neon-live.mp4` / `.gif` | 1080×1920, 8 s | neón vivo en video |
| `exports/ae-dude-clone-{1024,512,256,128}.png` | PNG cuadrado, transparente | ícono / avatar |
| `exports/ae-dude-picasso-{1024,512,256,128}.png` | PNG cuadrado, crema | ícono / avatar |
| `exports/ae-dude-neon-{1024,512,256,128}.png` | PNG cuadrado, muro oscuro | ícono / avatar |
| `favicon.svg` / `favicon.ico` | SVG / ICO 16–64 | solo la æ, cian sobre azul noche |
| `exports/review.png` | PNG | las cuatro versiones lado a lado |
| `data/strokes.json` | JSON | trazos vectoriales (puntos, `d`, grupo, caja) |
| `data/single_line.json` | JSON | la línea única: 181 segmentos `ink` / `bridge` / `retrace` |
| `tools/` | Python + bash | el proceso completo de reconstrucción |
| `index.html` | HTML | galería (GitHub Pages) |

## Uso

- **Espacio libre:** deja alrededor del logo al menos **1/8 del ancho del marco** (≈ el radio de la esquina del marco) sin texto ni otros elementos.
- **Tamaño mínimo:** el æ dude completo a **128 px de alto** en pantalla o **25 mm** impreso. Más pequeño, usa el favicon (solo la æ), que funciona hasta 16 px.
- **No** lo deformes, no rellenes los tubos, no cambies los colores fuera de esta paleta, no le pongas sombras ni contornos extra. Las versiones de línea van en un solo color.

### Colores

| Uso | Hex |
|---|---|
| Neón — núcleo blanco-cian (muestreado del original) | `#90EDFF` |
| Neón — tubo cian (muestreado) | `#4FACDC` |
| Neón — halo azul (muestreado) | `#0835A9` |
| Neón — resplandor profundo (muestreado) | `#000557` |
| Neón — fondo (muestreado) | `#00001B` |
| Neón vivo (render): núcleo / tubo / resplandor | `#D9F6FF` / `#38C8FF` / `#1E6BFF`, `#1446FF` |
| Papel crema | `#F3EEE3` |
| Tinta negra | `#000000` (clon) · `#141414` (Picasso) |
| Acento plano técnico (Picasso) | `#295CCC` |
| Cuadros de la marca (galería) | amarillo `#F0BE28` · azul `#2864D2` · verde `#32A050` |

## Reconstruir

```bash
pip install numpy scipy opencv-python scikit-image networkx cairosvg cairocffi pillow   # + ffmpeg
bash tools/rebuild.sh            # video → clon → Picasso → neón, en build/ (ignorado por git)
python3 tools/neon_still.py      # opcional: toma fija del neón (requiere playwright + chromium)
python3 tools/exports.py         # íconos, favicon y clon blanco
```

| Script | Paso |
|---|---|
| `stack.py` | alinea (ECC afín) y apila por mediana los cuadros 20–170 a 4× |
| `skel.py` | máscara del tubo y esqueleto |
| `graph.py` | grafo del esqueleto → aristas |
| `vec.py` | aristas → trazos Bézier suaves (`strokes.json`) |
| `render_clone.py` | agrupa trazos, escribe el SVG/PNG del clon y la superposición de control |
| `euler.py` | recorrido de Euler: una línea, saltos de puente mínimos (`single_line.json`) |
| `picasso.py` | dibuja la línea única sobre crema + cuadros de la animación |
| `neon_prep.py` / `neon_render.py` | capas de tubo/núcleo/resplandor, muro de ladrillo y render del video de neón |
| `neon_html.py` | versión HTML viva del neón |
| `exports.py`, `neon_still.py` | exportaciones derivadas |

Los comandos de ffmpeg para extraer cuadros y codificar MP4/GIF en `rebuild.sh` se reconstruyeron a partir de los parámetros de los archivos; pueden diferir en detalles (p. ej. el MP4 de neón publicado lleva una pista de audio vacía).

## Licencia

- Código (`tools/`, el JavaScript de `neon/ae-logo-neon-live.html` e `index.html`): **MIT** — ver [`LICENSE`](LICENSE).
- Obras (imágenes, videos, SVG, datos de trazos): **CC BY 4.0** — ver [`LICENSE-ASSETS.md`](LICENSE-ASSETS.md). Atribución: `æ dude · Yael Méndez · Lutheran Institute`.
- **Marca:** el æ dude identifica los proyectos de Yael Méndez. Usar la imagen es libre bajo CC BY; solo no presentes la obra de un tercero como si fuera de Yael o del Instituto (detalles en `LICENSE-ASSETS.md`).
- **#OPENSOURCEWARE:** MIT es la punta del iceberg; una licencia OPENSOURCEWARE propia está prevista y se ofrecerá además, sin revocar estas libertades — ver [`OPENSOURCEWARE.md`](OPENSOURCEWARE.md).
- Tipografías de la galería: Nimbus Sans Narrow Bold (URW, AGPL-3.0 con excepción de fuentes) y JetBrains Mono (OFL-1.1).

---
*Make something agents want.* · æ · #opensourceware
