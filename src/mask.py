# the ring from the page, in letters: shadow = full lines, light plates and rims = paper. A man in a boat under it, for size
from PIL import Image
import numpy as np, json, math, sys
p='../'; H=int(sys.argv[1]) if len(sys.argv)>1 else 200
im=Image.open(p+'ring.webp').convert('RGBA'); bb=im.split()[-1].point(lambda v:255 if v>60 else 0).getbbox(); im=im.crop(bb)
RW=int(H*2*im.size[0]/im.size[1]); r=np.asarray(im.resize((RW*4,H*8),Image.LANCZOS)).astype(float)
cell=lambda c:c.reshape(H,8,RW,4).mean((1,3))
a=cell((r[...,3]>110).astype(float)); lit=cell(r[...,0]*(r[...,3]>110))/np.maximum(a,.05); pl=cell(r[...,1]*(r[...,3]>110))/np.maximum(a,.05)
on=a>.42
rim=on&(lit>118)
# plates: big enough and bright enough ones stay paper; fewer of them where the ring lies in shadow
blk=np.zeros_like(pl)
for y in range(0,H,2):                 # plates are at least two lines high and four letters wide, so they read as plates
    for x in range(0,RW,4): blk[y:y+2,x:x+4]=(pl*on)[y:y+2,x:x+4].sum()/max(1,on[y:y+2,x:x+4].sum())
hole=on&~rim&((blk>92)&(lit>14)|(blk>99))
# the rims: a clean white line, and a dark hairline where the band ends
def runs(b):
    o=[];x=0
    while x<len(b):
        if b[x]:
            s=x
            while x<len(b) and b[x]: x+=1
            o.append([s,x])
        x+=1
    return o
for y in range(H):
    for s,e in runs(hole[y]):
        if e-s<3: hole[y,s:e]=False
# outside of the band: full lines. Everything past the first bright rim is the inside wall: every other line, so it falls back
hi=cell((r[...,0]>150)*(r[...,3]>110)); xr=np.full(H,RW)
for y in range(H):
    c=[s for s,e in runs(hi[y]>.30) if on[y,:s].sum()>6]
    if c: xr[y]=c[0]
t=xr.copy().astype(float)
for y in range(H): t[y]=np.median(xr[max(0,y-3):y+4])
X=np.arange(RW)[None,:]; T=t[:,None]; Y=np.arange(H)[:,None]
band=(X>=T-1)&(X<T+3)                                     # one clean rim all the way round
inner=X>=T+3
M=on&~band&np.where(inner,(Y%2==0),~hole)
pad=14; W=RW+pad*2; rows=[]
for y in range(H):
    seg=runs(M[y]); m=[]
    for s in seg:
        if m and s[0]-m[-1][1]<2: m[-1][1]=s[1]
        else: m.append(s)
    rows.append([[s+pad,e+pad] for s,e in m if e-s>=2])
# boat
bw=46; b=Image.open(p+'boat.png').convert('RGBA').split()[-1]; b=b.crop(b.getbbox()); bh=max(6,int(bw/2*b.size[1]/b.size[0])); g=np.asarray(b.resize((bw*4,bh*8))).astype(float).reshape(bh,8,bw,4).mean((1,3))>105
bx=int(W*.60); rows+= [[]]*3
wl=len(rows)+int(bh*.80)
for y in range(bh): rows.append([[s+bx,e+bx] for s,e in runs(g[y]) if e-s>=2])
base=len(rows)-bh
def wave(y,n):
    k=[];x=0
    ph=17*n%23; L=int(20+n*4)
    x=-ph
    while x<W:
        s,e=max(0,x),min(W,x+L)
        if e-s>=6: k.append([s,e])
        x+=L+5+n
    return k
for n in range(0,40):
    y=wl+n*2
    while len(rows)<=y: rows.append([])
    w=[]
    for s,e in wave(y,n):
        # leave the boat free
        if y<base+bh and e>bx-3 and s<bx+bw+3:
            if s<bx-9: w.append([s,bx-3])
            if e>bx+bw+9: w.append([bx+bw+3,e])
        else: w.append([s,e])
    rows[y]=sorted(rows[y]+w)
json.dump({'W':W,'line':wl,'rows':rows},open('mask.json','w')); print('W',W,'H',H,'ring cells',int(M.sum()),'water from line',wl)
