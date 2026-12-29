# the picture the source is poured into: broken ring, man in a boat with a lantern, water
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, json, math, sys
p='../'; W=int(sys.argv[1]) if len(sys.argv)>1 else 240; ringH=int(W*.40); bw=int(W*.80)
K=8                                     # 8 x 16 pixels to a letter
def alpha(f): return Image.open(p+f).convert('RGBA').split()[-1]
ring=alpha('ring.webp'); ring=ring.crop(ring.getbbox()); rw=int(ringH*2*ring.size[0]/ring.size[1])
boat=alpha('boat.png'); boat=boat.crop(boat.getbbox()); bh=int(bw/2*boat.size[1]/boat.size[0])
line=ringH+int(bh*.16)                  # waterline row
H=line+400
im=Image.new('L',(W*K,H*2*K),0)
rx=int(W*.04)
im.paste(ring.resize((rw*K,ringH*2*K)),(rx*K,0))
im.paste(0,(0,(line-1)*2*K,W*K,H*2*K))
B=boat.resize((bw*K,bh*2*K)); bx=int(W*.13); by=line-int(bh*.86)
halo=Image.new('L',im.size,0); halo.paste(B,(bx*K,by*2*K)); halo=halo.point(lambda v:255 if v>100 else 0)
wide=halo.resize((W*2,H*2)).filter(ImageFilter.MaxFilter(7)).resize(im.size)
im.paste(0,(0,0),wide); 
g=np.asarray(im.resize((W,H),Image.BOX)).astype(float)/255; b=np.asarray(halo.resize((W,H),Image.BOX)).astype(float)/255
wd=np.asarray(wide.resize((W,H),Image.BOX))>127
rows=[]
import random; random.seed(4)
for y in range(H):
    on=(g[y]>.5)|(b[y]>.45)
    if y>=line:
        n=y-line; k=n/60
        for x in range(W):
            if n%2 or n<1: break
            if wd[y][x]: continue
            per=44+n*.9                                   # swell: long lens-shaped strokes, longer as they come nearer
            s=math.sin((x+n*7.3)/per*2*math.pi+2.1*math.sin(n*.55))+.45*math.sin(x/9.+n*1.9)
            lim=-.62+.006*n
            # the boat's shadow and the lantern's light on the water
            cx=bx+bw*.48; 
            if n<18 and abs(x-cx)<bw*.43*(1-n/30): lim=.75
            lx=bx+bw*.86+2.5*math.sin(n*1.7)
            if abs(x-lx)<3+n*.12 and n<40: lim=-9 if n%4==0 else 9
            on[x]=s>lim
    seg=[];x=0
    while x<W:
        if on[x]:
            a=x
            while x<W and on[x]: x+=1
            seg.append([a,x])
        x+=1
    # close hair gaps, drop crumbs
    m=[]
    for s in seg:
        if m and s[0]-m[-1][1]<2: m[-1][1]=s[1]
        else: m.append(s)
    rows.append([s for s in m if s[1]-s[0]>=3])
json.dump({'W':W,'line':line,'rows':rows},open('mask.json','w')); print(W,line,rw,bh)
