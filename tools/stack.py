import cv2,numpy as np,glob
fs=sorted(glob.glob('frames/f_*.png'))
ref=cv2.imread(fs[90]).astype(np.float32)
refg=cv2.GaussianBlur(cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY),(0,0),1)
S=4
acc=[]
crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,100,1e-5)
for i in range(20,170,2):
    im=cv2.imread(fs[i]).astype(np.float32)
    g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(0,0),1)
    M=np.eye(2,3,dtype=np.float32)
    try: cc,M=cv2.findTransformECC(refg,g,M,cv2.MOTION_AFFINE,crit,None,5)
    except Exception as e: print(i,e); continue
    # warp at 4x directly
    M4=M.copy(); M4[:,2]*=S
    up=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    w=cv2.warpAffine(up,M4,(296*S,400*S),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    acc.append(np.clip(w,0,255).astype(np.uint8)); 
    if i%20==0: print(i,round(cc,4))
A=np.stack(acc); med=np.median(A,axis=0).astype(np.uint8)
cv2.imwrite('stack_med_4x.png',med)
cv2.imwrite('ref_4x.png',cv2.resize(ref.astype(np.uint8),None,fx=S,fy=S,interpolation=cv2.INTER_LANCZOS4))
print(len(acc))
