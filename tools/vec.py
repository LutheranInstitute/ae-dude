import numpy as np, json, math
from scipy.ndimage import gaussian_filter1d
from skimage.measure import approximate_polygon
E=[np.array(e,float) for e in json.load(open('edges_4x.json'))]
SC=1080/1184
# cluster endpoints
ends=[]
for i,e in enumerate(E): ends+= [(i,0,e[0]),(i,1,e[-1])]
P=np.array([p for _,_,p in ends]); n=len(P)
par=list(range(n))
def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for a in range(n):
    for b in range(a+1,n):
        if np.hypot(*(P[a]-P[b]))<=4: par[f(a)]=f(b)
cl={}
for k in range(n): cl.setdefault(f(k),[]).append(k)
cen={r:P[v].mean(0) for r,v in cl.items()}
for k,(i,s,p) in enumerate(ends):
    c=cen[f(k)]
    if s==0: E[i][0]=c
    else: E[i][-1]=c
# chain edges through nodes by straightest continuation
def dirv(e,side,L=12):
    if side==0: a,b=e[0],e[min(L,len(e)-1)]
    else: a,b=e[-1],e[max(-L-1,-len(e))]
    v=b-a; return v/(np.hypot(*v)+1e-9)   # outward direction from node into edge
node_of={}
for k,(i,s,p) in enumerate(ends): node_of[(i,s)]=f(k)
inc={}
for (i,s),r in node_of.items(): inc.setdefault(r,[]).append((i,s))
pair={}
for r,lst in inc.items():
    lst=list(lst)
    cands=[]
    for a in range(len(lst)):
        for b in range(a+1,len(lst)):
            ia,sa=lst[a]; ib,sb=lst[b]
            if ia==ib: continue
            c=np.dot(dirv(E[ia],sa),dirv(E[ib],sb))  # -1 = straight through
            cands.append((c,lst[a],lst[b]))
    cands.sort(key=lambda t:t[0]); used=set()
    for c,x,y in cands:
        if c>-0.5: break
        if x in used or y in used: continue
        pair[x]=y; pair[y]=x; used|={x,y}
done=set(); strokes=[]
for i in range(len(E)):
    if i in done: continue
    # walk back to a start
    cur=(i,0); seen={i}
    while cur in pair and pair[cur][0] not in seen:
        j,s=pair[cur]; seen.add(j); cur=(j,1-s)
    start=cur  # (edge, side) where chain begins at this side
    j,s=start; pts=[]; 
    while True:
        e=E[j] if s==0 else E[j][::-1]
        pts.append(e if not pts else e[1:]); done.add(j)
        endside=(j,1-s)
        if endside in pair and pair[endside][0] not in done:
            j,s=pair[endside]
        else: break
    strokes.append(np.vstack(pts))
def smooth(p,sig=3.0):
    closed=np.hypot(*(p[0]-p[-1]))<3 and len(p)>20
    if closed:
        q=np.vstack([gaussian_filter1d(p[:-1,0],sig,mode='wrap'),gaussian_filter1d(p[:-1,1],sig,mode='wrap')]).T
        return np.vstack([q,q[:1]]),True
    q=np.vstack([gaussian_filter1d(p[:,0],sig,mode='nearest'),gaussian_filter1d(p[:,1],sig,mode='nearest')]).T
    q[0]=p[0]; q[-1]=p[-1]; return q,False
def cr_path(pts,closed):
    pts=pts*SC
    d=f'M{pts[0,0]:.1f},{pts[0,1]:.1f}'
    n=len(pts)
    for k in range(n-1):
        p0=pts[k-1] if k>0 else (pts[-2] if closed else pts[k]); p1=pts[k]; p2=pts[k+1]
        p3=pts[k+2] if k+2<n else (pts[1] if closed else pts[k+1])
        L=np.hypot(*(p2-p1))
        t1=(p2-p0); t1=t1/(np.hypot(*t1)+1e-9); t2=(p3-p1); t2=t2/(np.hypot(*t2)+1e-9)
        c1=p1+t1*L/3; c2=p2-t2*L/3
        d+=f' C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
    if closed: d+='Z'
    return d
out=[]
for s in strokes:
    q,closed=smooth(s)
    r=approximate_polygon(q,tolerance=0.7)
    if len(r)<2: continue
    L=float(np.hypot(*np.diff(q,axis=0).T).sum())*SC
    out.append(dict(d=cr_path(r,closed),closed=closed,len=L,pts=(q*SC).round(2).tolist(),cy=float(q[:,1].mean()*SC),cx=float(q[:,0].mean()*SC),bbox=[float(v) for v in [*(q.min(0)*SC),*(q.max(0)*SC)]]))
# label groups by region (in 1080x1460 coords)
for s in out:
    x0,y0,x1,y1=s['bbox']
    if (x1-x0)>900 or (y1-y0)>1200: s['g']='frame'
    elif y1<430: s['g']='ae'
    else: s['g']='figure'
out.sort(key=lambda s:({'frame':0,'ae':1,'figure':2}[s['g']],s['cy']))
json.dump(out,open('strokes.json','w'))
from collections import Counter
print(len(strokes),'strokes',Counter(s['g'] for s in out), 'total len',int(sum(s['len'] for s in out)))
