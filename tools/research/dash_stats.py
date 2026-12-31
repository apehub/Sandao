from PIL import Image
import numpy as np, glob, sys
src=sys.argv[1] if len(sys.argv)>1 else 'frames/a_*.png'
fs=sorted(glob.glob(src))
imgs=[np.array(Image.open(f).convert('L')).astype(np.int16) for f in fs]
H,W=imgs[0].shape
m0=imgs[0]>170; rows=m0.sum(axis=1); gy=H//2+int(rows[H//2:].argmax())
band=slice(gy-70,gy+20)
def prof(im): return (im[band]>170).sum(axis=0).astype(float)
def shift(a,b,maxs=60):
    best=(0,-1)
    for s in range(-maxs,maxs+1):
        v=(a[s:]*b[:len(b)-s]).sum() if s>=0 else (a[:s]*b[-s:]).sum()
        if v>best[1]: best=(s,v)
    return best[0]
ps=[prof(im) for im in imgs]
sh=[0]+[shift(ps[i-1],ps[i]) for i in range(1,len(ps))]
ev=[];i=1
while i<len(sh):
    if abs(sh[i])>=8:
        j=i;tot=0;n=0
        while j<len(sh) and abs(sh[j])>=8: tot+=sh[j];n+=1;j+=1
        ev.append(dict(start=i,end=j-1,n=n,total=tot,mean=tot/n))
        i=j
    else: i+=1
print('frames=%d ground_y=%d'%(len(sh),gy))
print('%5s %4s %3s %6s %6s  %s'%('start','end','len','total','mean','gap_to_prev'))
prev=None
for e in ev:
    gap=e['start']-prev if prev else 0
    print('%5d %4d %3d %+6d %+6.1f  %4d'%(e['start'],e['end'],e['n'],e['total'],e['mean'],gap))
    prev=e['end']
