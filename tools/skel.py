import cv2,numpy as np
from skimage.morphology import skeletonize, remove_small_objects, remove_small_holes
m=cv2.imread('stack_med_4x.png'); g=cv2.GaussianBlur(m[:,:,1],(0,0),1.2)
b=g>125
b[:10]=b[-10:]=False; b[:,:10]=b[:,-10:]=False
b=remove_small_holes(b,60); b=remove_small_objects(b,80)
cv2.imwrite('mask_4x.png',(b*255).astype(np.uint8))
sk=skeletonize(b)
np.save('skel.npy',sk)
dt=cv2.distanceTransform(b.astype(np.uint8),cv2.DIST_L2,5)
print('tube half-width median',np.median(dt[sk]), 'skel px',sk.sum())
v=cv2.cvtColor((b*90).astype(np.uint8),cv2.COLOR_GRAY2BGR); v[sk]=(0,0,255)
cv2.imwrite('/tmp/sk.png',v)
