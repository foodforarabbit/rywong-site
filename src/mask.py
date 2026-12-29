from ring3 import *
H=int(sys.argv[1]); W=int(H*float(sys.argv[2]) if len(sys.argv)>2 else H*1.5)
cam=dict(R=10,wid=5.0,th=.75,roll=0,yaw=-.86,pitch=-.20,sink=3.2,dist=17,xoff=2.55,look=.455,fov=.735,gap=(.92,.19))
t,k,a,z,d,ro,SS=render(W,H,None,**cam); f=lambda c:cells(c.astype(float),SS); R,wid=10,cam['wid']
NA,NZ=230,20; ga=np.floor((a+np.pi)/(2*np.pi)*NA); gz=np.floor((z/wid+.5)*NZ); p=lambda sa,sz,s:hsh(np.floor(ga/sa),np.floor(gz/sz),s)
# many small plates, few large: small known things make a big thing big
hole=(k<3)&((p(3,4,1)>.955)|(p(2,2,2)>.935)|(p(1,2,3)>.93)|((p(8,7,4)>.90)&(ga%2==0)&(gz%2==0)))
fr=(a+np.pi)/(2*np.pi)*NA/23%1; seam=(k==1)&(fr<.050)
on=f(k>0)>.5; outw=f(k==1)>=.5; rim=f(k==3); T=cells(np.where(k>0,t,0),SS)/np.maximum(f(k>0),.01)
yy=np.arange(H)[:,None]; xx=np.arange(W)[None,:]
graz=cells(np.abs(np.gradient(np.where(k==1,gz,0),axis=1)),SS); hl=(f(hole)>.5)&(yy>H*.36); sm=(f(seam)>.42)&(yy>H*.34)
inner=on&~outw&(rim<.4); far=T>19
M=on&(rim<.4)&(outw|(yy%2==0))&~sm&~(hl&outw)
# the rim: paper, with a thin dark line on its far edge so the arch keeps its outline against the sky
rimc=(rim>=.4)
for y in range(H):
    for s,e in runs(rimc[y]):
        if e<W and not on[y,min(W-1,e)] and e-s>=3: M[y,max(s+1,e-4):e]=True
hor=int(H*(.5+.5*math.tan(cam['look'])/cam['fov']))
rows=[]
for y in range(H):
    m=[]
    for s in runs(M[y]):
        if m and s[0]-m[-1][1]<2: m[-1][1]=s[1]
        else: m.append(list(s))
    rows.append([q for q in m if q[1]-q[0]>=2])
# where the legs meet the water: calm rings; the boat between the legs, a speck
im=Image.open('../boat.png').convert('RGBA').split()[-1]; im=im.crop(im.getbbox()); bw=int(W*.115); bh=max(5,int(bw/2*im.size[1]/im.size[0])); g=np.asarray(im.resize((bw*4,bh*8))).astype(float).reshape(bh,8,bw,4).mean((1,3))>100
bx=int(W*.44); wl=hor+max(4,int(H*.045)); by=wl-int(bh*.80); boat=np.zeros((H+80,W),bool); boat[by:by+bh,bx:bx+bw]=g
while len(rows)<H+80: rows.append([])
ON=np.zeros((H+80,W),bool); ON[:H]=on
hal=np.zeros_like(boat); ys,xs=np.where(boat)
for y,x in zip(ys,xs): hal[max(0,y-1):y+1,max(0,x-3):x+4]=True
for y in range(hor,H+80):
    n0=y-hor
    if n0%2 and n0>0: pass
    w=np.zeros(W,bool)
    if n0==0: w[:]=True
    elif n0%2==0:
        kk=n0/40; L=14+70*kk; v=np.sin(np.arange(W)/L*6.28+2.4*math.sin(y*1.7)+y*.9)+.3*np.sin(np.arange(W)/4.3+y*2.7); w=v>-.30+.30*kk
    o=ON[y]; keep=w&~hal[y]
    for s,e in runs(o): keep[max(0,s-2):e+2]=False
    seg=[list(q) for q in runs(keep) if q[1]-q[0]>=7]+[q for q in runs(boat[y]) if q[1]-q[0]>=2]
    rows[y]=sorted(rows[y]+seg)
if len(rows)>H: pass
top=next(i for i,r in enumerate(rows) if r); rows=rows[max(0,top-1):]
json.dump({'W':W,'line':hor,'rows':rows},open('mask.json','w')); print('W',W,'H',H,'cells',int(M.sum()),'horizon',hor,'total',sum(e-s for r in rows for s,e in r))
