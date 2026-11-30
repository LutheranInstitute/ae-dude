import numpy as np, json, cv2
from scipy.ndimage import convolve, gaussian_filter1d, label
from skimage.morphology import skeletonize
sk=np.load('skel.npy').astype(bool)
K=np.ones((3,3),int); K[1,1]=0
def nbcount(s): return convolve(s.astype(int),K,mode='constant')*s
NB=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def trace(sk):
    deg=nbcount(sk)
    node=(deg!=2)&sk
    lab,n=label(node,structure=np.ones((3,3)))
    H,W=sk.shape
    visited=np.zeros_like(sk)
    edges=[]
    nodepx=list(zip(*np.nonzero(node)))
    def walk(start,first):
        path=[start,first]; visited[first]=True
        prev,cur=start,first
        while True:
            if node[cur]: break
            nxt=None
            for dy,dx in NB:
                q=(cur[0]+dy,cur[1]+dx)
                if 0<=q[0]<H and 0<=q[1]<W and sk[q] and q!=prev and q not in path[-3:]:
                    if node[q]: nxt=q; break
                    if not visited[q]: nxt=q
            if nxt is None: break
            if not node[nxt]: visited[nxt]=True
            path.append(nxt); prev,cur=cur,nxt
        return path
    for p in nodepx:
        for dy,dx in NB:
            q=(p[0]+dy,p[1]+dx)
            if 0<=q[0]<H and 0<=q[1]<W and sk[q] and not node[q] and not visited[q]:
                visited[q]=True
                pa=walk(p,q)
                edges.append(pa)
    # pure loops
    rest=sk&~visited&~node
    lr,nr=label(rest,structure=np.ones((3,3)))
    for k in range(1,nr+1):
        ys,xs=np.nonzero(lr==k); s=(ys[0],xs[0]); visited[s]=True
        nxt=[(s[0]+dy,s[1]+dx) for dy,dx in NB if rest[s[0]+dy,s[1]+dx]]
        if nxt:
            pa=walk(s,nxt[0]); edges.append(pa+[s])
    return edges,lab,deg
# iterative spur pruning
for it in range(3):
    edges,lab,deg=trace(sk)
    removed=0
    for e in edges:
        a,b=e[0],e[-1]
        da,db=deg[a],deg[b]
        L=len(e)
        if ((da==1 and db>=3) or (db==1 and da>=3)) and L<22:
            for p in e:
                if deg[p]<=2 or p in (a,b) and deg[p]==1: sk[p]=False
            removed+=1
        elif da==1 and db==1 and L<10:
            for p in e: sk[p]=False
            removed+=1
    sk=skeletonize(sk)
    print('iter',it,'edges',len(edges),'removed',removed)
    if removed==0: break
edges,lab,deg=trace(sk)
# dedupe edges (each traced from both ends)
seen=set(); out=[]
for e in edges:
    key=frozenset([tuple(e[0]),tuple(e[-1]),len(e)])
    k2=(min(e[0],e[-1]),max(e[0],e[-1]),len(e))
    if k2 in seen: continue
    seen.add(k2); out.append(e)
out=[e for e in out if len(e)>=4]
print('final edges',len(out),'endpoints',int((deg==1).sum()),'junction px',int((deg>=3).sum()))
json.dump([[ [int(x),int(y)] for y,x in e] for e in out],open('edges_4x.json','w'))
