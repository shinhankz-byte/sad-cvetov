import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
import potrace
inkv=np.load('inkv.npy')
ink=inkv>0.35
lab,n=ndi.label(ink,structure=np.ones((3,3)))
objs=ndi.find_objects(lab)
ROWS=[ # band y0,y1, baseline, glyphs (char,x0,x1)
(40,93,78,"А55-103 а103-140 Б160-205 б205-240 В255-292 в292-330 Г340-378 г378-410 Д430-470 д470-510"),
(90,145,131,"Е70-100 е100-130 Ё160-190 ё190-222 Ж250-318 ж318-370 З395-427 з427-465"),
(144,192,184,"И68-102 и102-140 Й170-203 й203-240 К265-307 к307-340 Л370-408 л408-445"),
(198,245,236,"М75-125 м125-170 Н210-251 н251-285 О310-344 о344-370 П395-442 п442-476"),
(252,312,289,"Р68-106 р106-150 С185-214 с214-245 Т270-329 т329-375 У408-439 у439-475"),
(306,364,342,"Ф68-105 ф105-140 Х170-215 х215-255 Ц283-327 ц327-370 Ч400-432 ч432-465"),
(360,410,395,"Ш68-113 ш113-160 Щ193-246 щ246-300 ъ330-360 ы395-440 ь460-485"),
(410,452,448,"Э66-96 э96-115 Ю140-195 ю195-230 Я255-294 я294-330")]
XH=17.0  # px x-height in sample
U=400/XH # units per px
S=8      # upscale
G={}
used=set()
for y0,y1,base,spec in ROWS:
    gl=[(t[0],*map(int,t[1:].split('-'))) for t in spec.split()]
    for i,s in enumerate(objs):
        ys,xs=s; cy=(ys.start+ys.stop)/2; cx=(xs.start+xs.stop)/2
        if ys.stop-ys.start>200: continue
        if not(y0<=cy<y1): continue
        for ch,a,b in gl:
            if a<=cx<b: G.setdefault(ch,{'comps':[],'base':base})['comps'].append(i+1); used.add(i+1)
print('glyphs',len(G),'unused comps',[ (objs[i-1][0].start,objs[i-1][1].start) for i in range(1,n+1) if i not in used and objs[i-1][0].stop-objs[i-1][0].start<200])
out={}
for ch,g in G.items():
    m=np.isin(lab,g['comps'])
    m=ndi.binary_dilation(m,iterations=1)  # include AA fringe
    ys,xs=np.where(m); x0,x1,y0,y1=xs.min()-2,xs.max()+3,ys.min()-2,ys.max()+3
    v=np.where(m,inkv,0)[y0:y1,x0:x1]
    im=Image.fromarray((v*255).astype(np.uint8)).resize(((x1-x0)*S,(y1-y0)*S),Image.BICUBIC)
    arr=ndi.gaussian_filter(np.array(im).astype(float),S*0.45)
    bm=arr>105
    bm=ndi.binary_opening(bm,iterations=1)
    tr=potrace.Bitmap(~bm).trace(turdsize=30,alphamax=1.0,opticurve=True,opttolerance=0.6)
    def P(p): # upscaled px -> units, origin: glyph left x0, baseline
        return (int(round((p[0]/S)*U)), int(round(((p[1]/S)+y0-g['base'])*U)))
    d=[]
    for c in tr:
        st=P((c.start_point.x,c.start_point.y)); d.append(f"M{st[0]} {st[1]}")
        for seg in c.segments:
            if seg.is_corner:
                a=P((seg.c.x,seg.c.y)); e=P((seg.end_point.x,seg.end_point.y)); d.append(f"L{a[0]} {a[1]}L{e[0]} {e[1]}")
            else:
                a=P((seg.c1.x,seg.c1.y)); b=P((seg.c2.x,seg.c2.y)); e=P((seg.end_point.x,seg.end_point.y)); d.append(f"C{a[0]} {a[1]} {b[0]} {b[1]} {e[0]} {e[1]}")
        d.append("Z")
    # skeleton endpoints at 1x-ish (use upscaled/2)
    sk=skeletonize(bm)
    nb=ndi.convolve(sk.astype(int),np.ones((3,3),int),mode='constant')-1
    ey,ex=np.where(sk&(nb==1))
    pts=[P((x,y)) for x,y in zip(ex,ey)]
    # all skeleton points for fallback
    sy,sx=np.where(sk)
    allp=[P((x,y)) for x,y in zip(sx,sy)]
    w=int(round((x1-x0)*U))
    entry=min(pts,key=lambda p:p[0]) if pts else min(allp,key=lambda p:p[0])
    exit_=max(pts,key=lambda p:p[0]) if pts else max(allp,key=lambda p:p[0])
    # ink profiles per 25-unit band, y from -1000 to 500
    L=[];R=[]
    yy,xx=np.where(bm)
    ux=(xx/S)*U; uy=((yy/S)+y0-g['base'])*U
    for b in range(60):
        lo=-1000+b*25; sel=(uy>=lo)&(uy<lo+25)
        if sel.any(): L.append(int(ux[sel].min())); R.append(int(ux[sel].max()))
        else: L.append(None); R.append(None)
    out[ch]=dict(d="".join(d),w=w,L=L,R=R)
json.dump(out,open('glyphs.json','w'),ensure_ascii=False)
print(len(out), sum(len(v['d']) for v in out.values()))
for ch in "АаБбоиД": print(ch,out[ch]['w'],out[ch]['i'],out[ch]['o'])
