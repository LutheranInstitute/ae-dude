import json, numpy as np, cairocffi as cairo, cv2
S=json.load(open('strokes.json'))
W,H=1080,1920; sc=0.9; ox=(W-1080*sc)/2; oy=(H-1460*sc)/2-30
fig=[s for s in S if s['g']=='figure']; fig.sort(key=lambda s:s['cy'])
# figure ignition order: face/neck lines first (closest to face center), then hair, then hoodie — use cy bands
groups=[('frame',[s for s in S if s['g']=='frame']),('ae',[s for s in S if s['g']=='ae'])]
face=[s for s in fig if 760<=s['cy']<1060 and s['cx']<560]
hair=[s for s in fig if s['cy']<760 or (s['cx']>=560 and s['cy']<1060)]
rest=[s for s in fig if s not in face and s not in hair]
groups+= [('face',face),('hair',hair),('hoodie',rest)]
print([(g,len(v)) for g,v in groups])
def mask(strokes,w):
    surf=cairo.ImageSurface(cairo.FORMAT_A8,W,H); cr=cairo.Context(surf)
    cr.translate(ox,oy); cr.scale(sc,sc); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for s in strokes:
        p=s['pts']; cr.move_to(*p[0])
        for q in p[1:]: cr.line_to(*q)
        if s['closed']: cr.close_path()
    cr.stroke(); surf.flush()
    a=np.frombuffer(surf.get_data(),np.uint8).reshape(H,surf.get_stride())[:,:W]
    return a.astype(np.float32)/255
tube=[];core=[];glow=[]
for g,st in groups:
    t=mask(st,13); c=mask(st,4.5)
    t=cv2.GaussianBlur(t,(0,0),1.0); c=cv2.GaussianBlur(c,(0,0),1.2)
    h=cv2.resize(t,(W//2,H//2),interpolation=cv2.INTER_AREA)
    gl=0.55*cv2.GaussianBlur(h,(0,0),4)+0.35*cv2.GaussianBlur(h,(0,0),14)+0.25*cv2.GaussianBlur(h,(0,0),45)
    tube.append(t.astype(np.float16)); core.append(c.astype(np.float16)); glow.append(gl.astype(np.float16))
np.savez('neon_layers.npz',tube=np.stack(tube),core=np.stack(core),glow=np.stack(glow),names=np.array([g for g,_ in groups]))
# pulse path: ink segments of the single line in screen coords, plus per-point group index
seq=json.load(open('single_line.json'))
P=[]
for s in seq:
    if s['kind']=='bridge': continue
    for q in s['pts']: P.append([q[0]*sc+ox,q[1]*sc+oy])
np.save('pulse_path.npy',np.array(P,np.float32))
# brick wall
rng=np.random.default_rng(3)
wall=np.zeros((H,W,3),np.float32)
bh,bw=46,120
for r in range(H//bh+1):
    off=(r%2)*bw//2
    for c in range(-1,W//bw+2):
        x0=c*bw-off; y0=r*bh
        col=np.array([0.030,0.032,0.060])*(0.75+0.5*rng.random())
        wall[y0+3:y0+bh-3, max(0,x0+4):max(0,x0+bw-4)]=col
noise=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),1.5)*0.006
wall+=noise[:,:,None]; wall=np.clip(wall,0,1)
np.save('wall.npy',wall.astype(np.float16))
print('ok')
