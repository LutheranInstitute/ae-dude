import json, numpy as np, networkx as nx, itertools
from scipy.spatial import cKDTree
import cv2
_ink=cv2.imread('ae-logo-clone.png',cv2.IMREAD_UNCHANGED)[:,:,3]>0
DT=cv2.distanceTransform((~_ink).astype(np.uint8),cv2.DIST_L2,3)
def cross_pen(A,B):
    L=np.hypot(*(B-A)); n=max(2,int(L/3)); t=np.linspace(0,1,n)[:,None]; Q=A+(B-A)*t
    keep=(np.hypot(*(Q-A).T)>14)&(np.hypot(*(Q-B).T)>14)
    Q=Q[keep].astype(int)
    if len(Q)==0: return 0
    Q[:,0]=Q[:,0].clip(0,1079); Q[:,1]=Q[:,1].clip(0,1459)
    return float((DT[Q[:,1],Q[:,0]]<3).sum())*6
S=json.load(open('strokes.json'))
G=nx.MultiGraph(); pos={}; nid=[0]
def node_at(p,tol=7):
    for k,q in pos.items():
        if np.hypot(*(np.array(q)-p))<=tol: return k
    k=nid[0]; nid[0]+=1; pos[k]=tuple(p); G.add_node(k); return k
for i,s in enumerate(S):
    p=np.array(s['pts'])
    a=node_at(p[0]); b=node_at(p[-1])
    G.add_edge(a,b,pts=p,kind='ink',grp=s['g'],sid=i)
def comps(): return [set(c) for c in nx.connected_components(G)]
def comp_points(c):
    P=[];meta=[]
    for u,v,k,d in G.edges(c,keys=True,data=True):
        if d['kind']!='ink': continue
        pts=d['pts']
        for j in range(0,len(pts),3): P.append(pts[j]); meta.append(('e',(u,v,k),j))
    for n in c: P.append(np.array(pos[n])); meta.append(('n',n,None))
    return np.array(P),meta
def split(edge,j):
    u,v,k=edge; d=G.edges[u,v,k]; pts=d['pts']
    j=max(2,min(len(pts)-3,j))
    w=nid[0]; nid[0]+=1; pos[w]=tuple(pts[j]); G.add_node(w)
    G.remove_edge(u,v,k)
    # orient pts u->v
    if np.hypot(*(pts[0]-np.array(pos[u])))>np.hypot(*(pts[0]-np.array(pos[v]))) and u!=v: u,v=v,u
    G.add_edge(u,w,pts=pts[:j+1],kind='ink',grp=d['grp'],sid=d['sid'])
    G.add_edge(w,v,pts=pts[j:],kind='ink',grp=d['grp'],sid=d['sid'])
    return w
def tangent_out(n):
    # outward direction at a degree-1 node
    for u,v,k,d in G.edges(n,keys=True,data=True):
        pts=d['pts']; P=np.array(pos[n])
        if np.hypot(*(pts[0]-P))<np.hypot(*(pts[-1]-P)): a,b=pts[0],pts[min(8,len(pts)-1)]
        else: a,b=pts[-1],pts[max(-9,-len(pts))]
        t=a-b; return t/(np.hypot(*t)+1e-9)
    return None
def bridge(a,b):
    A=np.array(pos[a]);B=np.array(pos[b]); L=np.hypot(*(B-A))
    ta=tangent_out(a) if G.degree(a)==1 else None; tb=tangent_out(b) if G.degree(b)==1 else None
    c1=A+(ta*L*0.18 if ta is not None else (B-A)*0.33)
    c2=B+(tb*L*0.18 if tb is not None else (A-B)*0.33)
    t=np.linspace(0,1,max(8,int(L/3)))[:,None]
    pts=(1-t)**3*A+3*(1-t)**2*t*c1+3*(1-t)*t**2*c2+t**3*B
    G.add_edge(a,b,pts=pts,kind='bridge',grp='hop',sid=-1)
    return L
# --- connect components: greedy Kruskal-like (repeat closest pair)
hops=[]; 
while True:
    C=comps()
    if len(C)==1: break
    data=[comp_points(c) for c in C]; trees=[cKDTree(P) for P,_ in data]
    best=None
    for i in range(len(C)):
        for j in range(i+1,len(C)):
            Pi,mi=data[i]; dd,idx=trees[j].query(Pi)
            Pj,mj=data[j]
            cost=dd+np.array([0 if m[0]=='n' and G.degree(m[1])%2==1 else 25 for m in mi])
            # penalty on j side
            pj=np.array([0 if mj[x][0]=='n' and G.degree(mj[x][1])%2==1 else 25 for x in idx])
            cost=cost+pj
            for a in np.argsort(cost)[:12]:
                c=cost[a]+cross_pen(Pi[a],Pj[idx[a]])
                if best is None or c<best[0]: best=(c,mi[a],mj[idx[a]])
    _,ma,mb=best
    def realize(m):
        if m[0]=='n': return m[1]
        return split(m[1],m[2])
    a=realize(ma); b=realize(mb); hops.append(bridge(a,b))
print('component bridges',len(hops))
# --- pair odd nodes
odd=[n for n in G.nodes if G.degree(n)%2]
H=nx.Graph(); W=nx.Graph()
for u,v,k,d in G.edges(keys=True,data=True):
    L=float(np.hypot(*np.diff(d['pts'],axis=0).T).sum())
    if not W.has_edge(u,v) or W[u][v]['w']>L: W.add_edge(u,v,w=L,k=k)
dist=dict(nx.all_pairs_dijkstra_path_length(W,weight='w'))
BIG=1e6
for a,b in itertools.combinations(odd,2):
    re=dist[a][b]*0.5; br=np.hypot(*(np.array(pos[a])-np.array(pos[b])))+80+cross_pen(np.array(pos[a]),np.array(pos[b]))
    H.add_edge(a,b,w=BIG-min(re,br),mode='retrace' if re<=br else 'bridge')
for dmy in ('D1','D2'):
    for a in odd: H.add_edge(dmy,a,w=BIG)
M=nx.max_weight_matching(H,maxcardinality=True,weight='w')
start=None; retr=0; nb=0
for a,b in M:
    if isinstance(a,str) or isinstance(b,str):
        n=b if isinstance(a,str) else a
        start=start or n; continue
    if H[a][b]['mode']=='bridge': hops.append(bridge(a,b)); nb+=1
    else:
        path=nx.dijkstra_path(W,a,b,weight='w')
        for u,v in zip(path[:-1],path[1:]):
            d=G.edges[u,v,W[u][v]['k']]
            G.add_edge(u,v,pts=d['pts'],kind='retrace',grp=d['grp'],sid=d['sid']); retr+=W[u][v]['w']
print('matching bridges',nb,'retrace len',int(retr))
# prefer to start at an odd node near the top-left of frame
odd2=[n for n in G.nodes if G.degree(n)%2]
print('odd remaining',len(odd2))
start=min(odd2,key=lambda n:pos[n][1]+pos[n][0]) if odd2 else min(G.nodes,key=lambda n:pos[n][1])
E=list(nx.eulerian_path(G,source=start,keys=True))
seq=[]; poly=[]
for u,v,k in E:
    d=G.edges[u,v,k]; p=d['pts']
    if np.hypot(*(p[0]-np.array(pos[u])))>np.hypot(*(p[-1]-np.array(pos[u]))): p=p[::-1]
    if u==v and poly:  # loop: orient doesn't matter
        pass
    seq.append(dict(kind=d['kind'],grp=d['grp'],pts=np.asarray(p).round(2).tolist()))
tot={k:sum(float(np.hypot(*np.diff(np.array(s['pts']),axis=0).T).sum()) for s in seq if s['kind']==k) for k in ('ink','bridge','retrace')}
print('segments',len(seq),'hops',sum(s['kind']=='bridge' for s in seq),{k:int(v) for k,v in tot.items()})
# continuity check
gaps=[np.hypot(*(np.array(a['pts'][-1])-np.array(b['pts'][0]))) for a,b in zip(seq[:-1],seq[1:])]
print('max joint gap',max(gaps))
json.dump(seq,open('single_line.json','w'))
