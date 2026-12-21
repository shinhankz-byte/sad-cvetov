import numpy as np
from PIL import Image
from scipy import ndimage as ndi
a=np.array(Image.open('sample.png')).astype(float)
al=a[...,3]/255;r,g,b=a[...,0],a[...,1],a[...,2]
dark=(r<90)&(g<90)&(b<90)&(np.abs(b-r)<40)
inkv=np.where(dark,al,0)          # ink coverage 0..1
np.save('inkv.npy',inkv)
ink=inkv>0.35
lab,n=ndi.label(ink,structure=np.ones((3,3)))
objs=ndi.find_objects(lab)
comps=[]
for i,s in enumerate(objs):
    ys,xs=s;area=int((lab[s]==i+1).sum())
    comps.append([ys.start,ys.stop,xs.start,xs.stop,area])
comps.sort(key=lambda c:((c[0]+c[1])/2))
for c in comps: print(c)
print(len(comps))
