import json, numpy as np, cairocffi as cairo, subprocess, os
from skimage.measure import approximate_polygon
seq=json.load(open('single_line.json')); S=json.load(open('strokes.json'))
HOPS=sum(s['kind']=='bridge' for s in seq)
# dense polyline with per-point time weight
P=[];Wt=[]
for s in seq:
    p=np.array(s['pts']); w={'ink':1.0,'bridge':1.0,'retrace':0.35}[s['kind']]
    if P: p=p[1:] if np.hypot(*(p[0]-P[-1]))<0.5 else p
    for q in p: P.append(q); Wt.append(w)
P=np.array(P); Wt=np.array(Wt)
seg=np.hypot(*np.diff(P,axis=0).T); tcum=np.concatenate([[0],np.cumsum(seg*Wt[1:])]); T=tcum[-1]
CREAM=(0xF3/255,0xEE/255,0xE3/255); INK=(0.08,0.08,0.08); BLUE=(0.16,0.36,0.80)
# accent geometry (logo coords 1080x1460)
def bbox(cond):
    B=np.array([s['bbox'] for s in S if cond(s)]); return [B[:,0].min(),B[:,1].min(),B[:,2].max(),B[:,3].max()]
fr=bbox(lambda s:s['g']=='frame'); ae=bbox(lambda s:s['g']=='ae')
eye=[s for s in S if s['g']=='figure' and s['closed']]
eye=min(eye,key=lambda s:(s['bbox'][2]-s['bbox'][0])) if eye else None
def accents(cr,alpha=1.0,ox=0,oy=0,extra=None):
    cr.save(); cr.set_source_rgba(*BLUE,0.75*alpha); cr.set_line_width(1.6)
    x0,y0,x1,y1=fr; m=26
    for (x,y,sx,sy) in [(x0,y0,-1,-1),(x1,y0,1,-1),(x0,y1,-1,1),(x1,y1,1,1)]:
        cx,cy=x+sx*m,y+sy*m
        cr.move_to(cx-16,cy); cr.line_to(cx+16,cy); cr.move_to(cx,cy-16); cr.line_to(cx,cy+16); cr.stroke()
        cr.arc(cx,cy,8,0,6.2832); cr.stroke()
    cx=(x0+x1)/2
    cr.set_dash([6,7]); cr.move_to(cx,y0-48); cr.line_to(cx,y0-10); cr.move_to(cx,y1+10); cr.line_to(cx,y1+48); cr.stroke()
    # ae guide lines: cap line & baseline extended into margins
    for y in (ae[1],ae[3]):
        cr.move_to(ae[0]-70,y); cr.line_to(ae[0]-14,y); cr.move_to(ae[2]+14,y); cr.line_to(ae[2]+70,y); cr.stroke()
    cr.set_dash([])
    # height dimension of ae
    xd=ae[0]-58; cr.move_to(xd,ae[1]); cr.line_to(xd,ae[3]); cr.stroke()
    for y in (ae[1],ae[3]): cr.move_to(xd-6,y+6); cr.line_to(xd+6,y-6); cr.stroke()
    if eye:
        ex=(eye['bbox'][0]+eye['bbox'][2])/2; ey=(eye['bbox'][1]+eye['bbox'][3])/2
        cr.set_dash([3,5]); cr.arc(ex,ey,46,0,6.2832); cr.stroke(); cr.set_dash([])
        cr.move_to(ex+46,ey); cr.line_to(ex+80,ey-30); cr.line_to(ex+120,ey-30); cr.stroke()
    cr.restore()
def label(cr,W,H,text,y,alpha=1.0,size=22):
    cr.save(); cr.select_font_face('DejaVu Sans Mono'); cr.set_font_size(size); cr.set_source_rgba(*BLUE,0.85*alpha)
    e=cr.text_extents(text); cr.move_to((W-e[2])/2,y); cr.show_text(text); cr.restore()
rng=np.random.default_rng(7)
def paper(W,H):
    n=(rng.normal(0,1,(H//2,W//2))*3).astype(np.int16)
    return n
def draw_line(cr,upto,sw=8.5):
    k=np.searchsorted(tcum,upto)
    if k<1: return None
    pts=P[:k]
    if k<len(P):
        f=(upto-tcum[k-1])/max(1e-9,tcum[k]-tcum[k-1]); tip=P[k-1]+(P[k]-P[k-1])*f; pts=np.vstack([pts,tip])
    cr.save(); cr.set_source_rgb(*INK); cr.set_line_width(sw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(*pts[0])
    for q in pts[1:]: cr.line_to(*q)
    cr.stroke(); cr.restore(); return pts[-1]
GRAIN=None
def frame(W,H,upto,acc_alpha,lab_alpha,scale,oy,pen=True):
    surf=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); cr=cairo.Context(surf)
    cr.set_source_rgb(*CREAM); cr.paint()
    cr.save(); cr.translate((W-1080*scale)/2,oy); cr.scale(scale,scale)
    if acc_alpha>0: accents(cr,acc_alpha)
    tip=draw_line(cr,upto)
    if pen and tip is not None and upto<T:
        cr.set_source_rgba(*BLUE,0.9); cr.set_line_width(2); cr.arc(*tip,14,0,6.2832); cr.stroke()
    cr.restore()
    return surf,cr
# ---- still PNG 1080x1460
surf,cr=frame(1080,1460,T,1,1,1.0,0,pen=False)
surf.write_to_png('ae-logo-picasso.png')
# ---- SVG
r=approximate_polygon(P,tolerance=0.6)
d='M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in r)
# capture accents as svg via cairo SVGSurface
sv=cairo.SVGSurface('/tmp/acc.svg',1080,1460); c2=cairo.Context(sv); accents(c2); sv.finish()
import re
acc=open('/tmp/acc.svg').read(); acc_body=re.search(r'<svg[^>]*>(.*)</svg>',acc,re.S).group(1)
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1460" width="1080" height="1460">
<title>æ logo — Picasso line intelligence (one continuous line, {HOPS} bridging hops)</title>
<rect width="1080" height="1460" fill="#F3EEE3"/>
<g id="blueprint">{acc_body}</g>
<path id="one-line" d="{d}" fill="none" stroke="#141414" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/>
</svg>'''
open('ae-logo-picasso.svg','w').write(svg)
print('svg path points',len(r),'subpaths',d.count('M'),'T',int(T),'hops',HOPS)
# ---- video 1080x1920, 30fps, 6.5s: 0.4s blueprint fade, 4.6s draw, 1.5s hold
os.makedirs('pframes',exist_ok=True)
FPS=30; N=int(6.5*FPS); sc=0.92; oy=(1920-1460*sc)/2-40
for i in range(N):
    t=i/FPS
    a=min(1,t/0.5)
    u=np.clip((t-0.4)/4.6,0,1); u=u*u*(3-2*u)*0.15+u*0.85  # slight ease
    surf,cr=frame(1080,1920,u*T,a,1,sc,oy,pen=True)
    lab=min(1,max(0,(t-5.0)/0.5))
    if lab>0:
        label(cr,1080,1920,'æ',oy+1460*sc+95,lab,40)
        label(cr,1080,1920,f'one line · {HOPS} hops · line intelligence',oy+1460*sc+140,lab,22)
    surf.write_to_png(f'pframes/p_{i:04d}.png')
print('frames',N)
