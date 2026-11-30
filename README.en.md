# æ dude

**Yael Méndez's logo** — a blue neon sign: a rounded frame, the **æ** ligature on top and, below it, a young person in left-facing profile wearing a hoodie. Every version lives here: the original video, the vector clone, the one-line version (*Picasso line intelligence*) and the living neon version (*neon live intelligence*), plus icons, favicon and the tools to rebuild it all.

🌐 Gallery: **https://lutheraninstitute.github.io/ae-dude/** · Español: [README.md](README.md)

![the four versions](exports/review.png)

## The versions

| Version | What it is |
|---|---|
| **Original** | The neon-sign clip (296×400, 30 fps, ~6 s) and a clean still made by aligning and median-stacking ~75 frames at 4×. |
| **Clone** (`clone/`) | Faithful vector: the neon tube traced as 13 px round-capped SVG strokes on a 1080×1460 canvas, grouped as `frame`, `ae` and `figure`. Black on transparent, plus a white variant. |
| **Picasso line intelligence** (`picasso/`) | **One continuous line** through the whole drawing: an Euler route over every stroke with **48 bridging hops** where the line has to cross between separate pieces. Black ink on cream paper with blue blueprint accents, plus a draw-on animation. |
| **Neon live intelligence** (`neon/`) | The sign lights up again: group-by-group **ignition** (frame → æ → face → hair → hoodie, 0–2.5 s), then a gentle **breathing** and a **thinking pulse** running along the single line; **it loops from 2.5 s** (5.5 s loop). As MP4/GIF and as a self-contained HTML (SVG + JS, no external requests; click to re-ignite; honours reduced motion). |

## Files

| Path | Format | Notes |
|---|---|---|
| `source/ae-dude-neon-original.mov` | HEVC 296×400, 6.07 s | original video |
| `source/ae-dude-median-still-4x.png` | PNG 1184×1600 | median-stacked still |
| `clone/ae-logo-clone.svg` | SVG 1080×1460 | **master file** |
| `clone/ae-logo-clone-white.svg` | SVG | white on transparent, for dark backgrounds |
| `clone/ae-logo-clone.png` | PNG 1080×1460 transparent | |
| `clone/ae-logo-clone-overlay.png` | PNG | QA: clone over the original |
| `picasso/ae-logo-picasso.svg` / `.png` | SVG / PNG 1080×1460, cream | one line, 48 hops |
| `picasso/ae-logo-picasso-draw.mp4` / `.gif` | 1080×1920, 6.5 s | the line drawing itself |
| `neon/ae-logo-neon-live.html` | self-contained HTML | live neon in the browser |
| `neon/ae-logo-neon-live.mp4` / `.gif` | 1080×1920, 8 s | live neon as video |
| `exports/ae-dude-clone-{1024,512,256,128}.png` | square PNG, transparent | icon / avatar |
| `exports/ae-dude-picasso-{1024,512,256,128}.png` | square PNG, cream | icon / avatar |
| `exports/ae-dude-neon-{1024,512,256,128}.png` | square PNG, dark wall | icon / avatar |
| `favicon.svg` / `favicon.ico` | SVG / ICO 16–64 | æ only, cyan on night blue |
| `exports/review.png` | PNG | the four versions side by side |
| `data/strokes.json` | JSON | vector strokes (points, `d`, group, bbox) |
| `data/single_line.json` | JSON | the single line: 181 `ink` / `bridge` / `retrace` segments |
| `tools/` | Python + bash | the full rebuild pipeline |
| `index.html` | HTML | gallery (GitHub Pages) |

## Usage

- **Clear space:** keep at least **1/8 of the frame width** (≈ the frame's corner radius) free of text and other elements around the logo.
- **Minimum size:** the full æ dude at **128 px tall** on screen or **25 mm** in print. Smaller than that, use the favicon (æ only), which holds down to 16 px.
- **Don't** distort it, fill the tubes, recolour it outside this palette, or add shadows or extra outlines. Line versions are single-colour.

### Colours

| Use | Hex |
|---|---|
| Neon — white-cyan core (sampled from the original) | `#90EDFF` |
| Neon — cyan tube (sampled) | `#4FACDC` |
| Neon — blue halo (sampled) | `#0835A9` |
| Neon — deep glow (sampled) | `#000557` |
| Neon — background (sampled) | `#00001B` |
| Neon live (render): core / tube / glow | `#D9F6FF` / `#38C8FF` / `#1E6BFF`, `#1446FF` |
| Cream paper | `#F3EEE3` |
| Ink black | `#000000` (clone) · `#141414` (Picasso) |
| Blueprint accent (Picasso) | `#295CCC` |
| Brand squares (gallery) | yellow `#F0BE28` · blue `#2864D2` · green `#32A050` |

## Rebuild

```bash
pip install numpy scipy opencv-python scikit-image networkx cairosvg cairocffi pillow   # + ffmpeg
bash tools/rebuild.sh            # video → clone → Picasso → neon, in build/ (git-ignored)
python3 tools/neon_still.py      # optional: neon still (needs playwright + chromium)
python3 tools/exports.py         # icons, favicon and white clone
```

| Script | Step |
|---|---|
| `stack.py` | aligns (affine ECC) and median-stacks frames 20–170 at 4× |
| `skel.py` | tube mask and skeleton |
| `graph.py` | skeleton graph → edges |
| `vec.py` | edges → smooth Bézier strokes (`strokes.json`) |
| `render_clone.py` | groups strokes, writes the clone SVG/PNG and the QA overlay |
| `euler.py` | Euler route: one line, minimal bridging hops (`single_line.json`) |
| `picasso.py` | draws the single line on cream + animation frames |
| `neon_prep.py` / `neon_render.py` | tube/core/glow layers, brick wall and neon video render |
| `neon_html.py` | live HTML neon |
| `exports.py`, `neon_still.py` | derived exports |

The ffmpeg commands in `rebuild.sh` for frame extraction and MP4/GIF encoding were reconstructed from the files' parameters and may differ in detail (e.g. the published neon MP4 carries an empty audio track).

## License

- Code (`tools/`, the JavaScript in `neon/ae-logo-neon-live.html`, and `index.html`): **MIT** — see [`LICENSE`](LICENSE).
- Artwork (images, videos, SVGs, stroke data): **CC BY 4.0** — see [`LICENSE-ASSETS.md`](LICENSE-ASSETS.md). Attribution: `æ dude · Yael Méndez · Lutheran Institute`.
- **Mark:** the æ dude identifies Yael Méndez's projects. Using the image is free under CC BY; just don't present a third party's work as Yael's or the Institute's (details in `LICENSE-ASSETS.md`).
- **#OPENSOURCEWARE:** MIT is the tip of the iceberg; an own OPENSOURCEWARE license is planned and will be offered in addition, never revoking these freedoms — see [`OPENSOURCEWARE.md`](OPENSOURCEWARE.md).
- Gallery fonts: Nimbus Sans Narrow Bold (URW, AGPL-3.0 with font exception) and JetBrains Mono (OFL-1.1).

---
*Make something agents want.* · æ · #opensourceware
