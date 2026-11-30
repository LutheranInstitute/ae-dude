#!/usr/bin/env bash
# Rebuild every æ dude asset from the source video.  Usage:  bash tools/rebuild.sh   (from the repo root)
# Needs: python3 + numpy scipy opencv-python scikit-image networkx cairosvg cairocffi pillow, and ffmpeg.
# The scripts use fixed relative filenames, so everything runs inside build/ and the results are copied back.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); B="$ROOT/build"
mkdir -p "$B/frames" "$B/pframes"; cp "$ROOT"/tools/*.py "$B/"; cd "$B"

# 1. frames from the original clip (296×400, 30 fps, ~6 s)
ffmpeg -v error -y -i "$ROOT/source/ae-dude-neon-original.mov" frames/f_%04d.png
# 2. clone: align + median-stack → mask → skeleton → graph → vector strokes → SVG/PNG
python3 stack.py          # → stack_med_4x.png (= source/ae-dude-median-still-4x.png)
python3 skel.py           # → mask_4x.png, skel.npy
python3 graph.py          # → edges_4x.json
python3 vec.py            # → strokes.json
python3 render_clone.py   # → ae-logo-clone.svg/.png, ae-logo-clone-overlay.png (groups strokes, rewrites strokes.json)
# 3. Picasso line intelligence: Euler route through every stroke (48 bridging hops)
python3 euler.py          # → single_line.json
python3 picasso.py        # → ae-logo-picasso.svg/.png + pframes/ (draw-on animation)
ffmpeg -v error -y -framerate 30 -i pframes/p_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 ae-logo-picasso-draw.mp4
ffmpeg -v error -y -i ae-logo-picasso-draw.mp4 -vf "fps=15,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" ae-logo-picasso-draw.gif
# 4. neon live intelligence: ignition (0–2.5 s) then a 5.5 s breathing + thinking-pulse loop
python3 neon_prep.py      # → neon_layers.npz (~47 MB), pulse_path.npy, wall.npy  (intermediates, not committed)
python3 neon_render.py 0 120 a.mp4
python3 neon_render.py 120 240 b.mp4
printf "file 'a.mp4'\nfile 'b.mp4'\n" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy ae-logo-neon-live.mp4
ffmpeg -v error -y -i ae-logo-neon-live.mp4 -vf "fps=12,scale=405:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" ae-logo-neon-live.gif
python3 neon_html.py      # → ae-logo-neon-live.html (self-contained SVG + JS)

# 5. copy back
cp stack_med_4x.png "$ROOT/source/ae-dude-median-still-4x.png"
cp ae-logo-clone.svg ae-logo-clone.png ae-logo-clone-overlay.png "$ROOT/clone/"
cp ae-logo-picasso.svg ae-logo-picasso.png ae-logo-picasso-draw.mp4 ae-logo-picasso-draw.gif "$ROOT/picasso/"
cp ae-logo-neon-live.mp4 ae-logo-neon-live.gif ae-logo-neon-live.html "$ROOT/neon/"
cp strokes.json single_line.json "$ROOT/data/"
cd "$ROOT" && python3 tools/exports.py   # icons, favicon, white clone (neon icons need exports/_neon_frame.png, see README)
echo "done — build/ holds the intermediates (git-ignored)"
