import numpy as np, cv2, subprocess, sys, time
L=np.load('neon_layers.npz'); TU=L['tube'].astype(np.float32); CO=L['core'].astype(np.float32); GL=L['glow'].astype(np.float32)
wall=np.load('wall.npy').astype(np.float32); PP=np.load('pulse_path.npy')
seg=np.hypot(*np.diff(PP,axis=0).T); cum=np.concatenate([[0],np.cumsum(seg)])
W,H=1080,1920; FPS=30; N=240; T0=2.5; LOOP=5.5
starts=[0.3,0.9,1.4,1.65,1.9]
def ign(t,t0):
    d=t-t0
    if d<0: return 0.0
    for a,b,v in [(0,.05,.75),(.05,.12,.04),(.12,.16,.95),(.16,.25,.12)]:
        if a<=d<b: return v
    if d<0.6: return 0.55+0.45*(d-0.25)/0.35
    return 1.0
def steady(t,g):
    ph=(t-T0)%LOOP
    b=0.93+0.07*np.sin(2*np.pi*ph/(LOOP/2)+g*0.9)
    # deterministic micro flickers inside the loop
    for (gg,c,amp) in [(3,1.7,.35),(2,3.9,.25),(0,4.6,.15)]:
        if g==gg and abs(ph-c)<0.12: b*=1-amp*(0.5+0.5*np.cos(ph*90))
    return b
yy,xx=np.mgrid[-40:41,-40:41]; BLOB=np.exp(-(xx**2+yy**2)/(2*9**2)).astype(np.float32)
def add_blob(img,x,y,a):
    x,y=int(x),int(y); h=40
    if x-h<0 or y-h<0 or x+h+1>img.shape[1] or y+h+1>img.shape[0]: return
    img[y-h:y+h+1,x-h:x+h+1]+=BLOB*a
tc=np.array([0.22,0.80,1.0],np.float32); cc=np.array([0.80,0.96,1.0],np.float32); gc=np.array([0.08,0.30,1.0],np.float32)
def render(i):
    t=i/FPS
    I=np.array([ign(t,s)*(steady(t,g) if t>=T0 else 1.0) for g,s in enumerate(starts)],np.float32)
    tube=np.tensordot(I,TU,1); core=np.tensordot(I,CO,1); glh=np.tensordot(I,GL,1)
    if t>=T0:
        u=((t-T0)%LOOP)/LOOP; d=u*cum[-1]
        k=np.searchsorted(cum,d); a=min(1,(t-T0)/0.4)
        for j,tr in enumerate([0,25,50,75,100]):
            kk=np.searchsorted(cum,(d-tr)%cum[-1]); x,y=PP[min(kk,len(PP)-1)]
            add_blob(core,x,y,a*0.9*(1-j/5))
    glow=cv2.resize(glh,(W,H),interpolation=cv2.INTER_LINEAR)
    core=np.minimum(core,2.0)*tube.clip(0.3,1)
    x=wall*(1+9*glow[:,:,None]*np.array([0.5,0.7,1.0]))+glow[:,:,None]*gc*1.15+tube[:,:,None]*tc*0.9+core[:,:,None]*cc*0.9
    x=1-np.exp(-1.5*x)
    return (x*255).astype(np.uint8)
if __name__=='__main__':
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    if out.endswith('.png'):
        cv2.imwrite(out,cv2.cvtColor(render(a),cv2.COLOR_RGB2BGR)); sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    t0=time.time()
    for i in range(a,b): p.stdin.write(render(i).tobytes())
    p.stdin.close(); p.wait(); print('done',a,b,round(time.time()-t0,1))
