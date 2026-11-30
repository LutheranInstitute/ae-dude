import json, numpy as np, cairosvg, cv2
S=json.load(open('strokes.json'))
for s in S:
    x0,y0,x1,y1=s['bbox']
    s['g']='frame' if (x1-x0)>900 else ('ae' if y1<520 and y0<350 else 'figure')
S.sort(key=lambda s:({'frame':0,'ae':1,'figure':2}[s['g']],s['cy'],s['cx']))
json.dump(S,open('strokes.json','w'))
SW=13
def svg(color='#000',sw=SW,bg=None):
    g={'frame':[], 'ae':[], 'figure':[]}
    for i,s in enumerate(S): g[s['g']].append(f'<path id="s{i}" d="{s["d"]}"/>')
    body=''.join(f'<g id="{k}">{"".join(v)}</g>' for k,v in g.items())
    bgr=f'<rect width="1080" height="1460" fill="{bg}"/>' if bg else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1460" width="1080" height="1460"><title>æ logo — vector clone</title>{bgr}<g fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{body}</g></svg>'
open('ae-logo-clone.svg','w').write(svg())
cairosvg.svg2png(bytestring=svg().encode(),write_to='ae-logo-clone.png',output_width=1080,output_height=1460)
# IoU vs mask
mask=cv2.resize(cv2.imread('mask_4x.png',0),(1080,1460),interpolation=cv2.INTER_AREA)>127
cl=cv2.imread('ae-logo-clone.png',cv2.IMREAD_UNCHANGED)[:,:,3]>127
iou=(mask&cl).sum()/(mask|cl).sum()
# tolerant: centerline coverage
k=np.ones((7,7),np.uint8)
md=cv2.dilate(mask.astype(np.uint8),k)>0; cd=cv2.dilate(cl.astype(np.uint8),k)>0
prec=(cl&md).sum()/cl.sum(); rec=(mask&cd).sum()/mask.sum()
print(f'IoU={iou:.3f} precision(±3px)={prec:.3f} recall(±3px)={rec:.3f}')
# overlay
ref=cv2.resize(cv2.imread('stack_med_4x.png'),(1080,1460),interpolation=cv2.INTER_AREA)
ov=(ref*0.8).astype(np.uint8)
red=cairosvg.svg2png(bytestring=svg('#ff2a2a',4).encode(),output_width=1080,output_height=1460)
r=cv2.imdecode(np.frombuffer(red,np.uint8),cv2.IMREAD_UNCHANGED); a=r[:,:,3:4]/255.
ov=(ov*(1-a)+r[:,:,:3]*a).astype(np.uint8)
cv2.imwrite('ae-logo-clone-overlay.png',ov)
