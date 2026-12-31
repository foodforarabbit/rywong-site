# the ring in 3D, in letters, falling apart: whole at one foot, bare ribs further round, then only pieces dropping into the sea
from ring3 import *
def vn(x,y,s,per=None):
    i,j=np.floor(x),np.floor(y); fx,fy=x-i,y-j; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy); w=(lambda q:q%per) if per else (lambda q:q)
    return (hsh(w(i),j,s)*(1-fx)+hsh(w(i+1),j,s)*fx)*(1-fy)+(hsh(w(i),j+1,s)*(1-fx)+hsh(w(i+1),j+1,s)*fx)*fy
def art(H,asp,cam,brk,spread,amt=1.0,drop=1.0,seed=3,tail=.10,sea=True,solidrim=False):
    W=int(H*asp); cam=dict(cam,gap=(0,-1)); t,k,a,z,d,ro,SS=render(W,H,None,**cam); wid=cam['wid']
    f=lambda c:cells(c.astype(float),SS)
    u=(a+np.pi)/(2*np.pi); v=z/wid+.5; NA=200; ga=np.floor(u*NA); gz=np.floor(v*16)
    da=np.abs((a-brk+np.pi)%(2*np.pi)-np.pi); dec=np.clip(1-da/spread,0,1)            # 1 at the break, 0 on the sound side
    nz=.50*vn(u*26,v*3.2,seed,26)+.30*vn(u*70,v*7,seed+1,70)+.20*vn(u*170,v*15,seed+2,170)
    lim=.20+amt*1.05*dec**1.25
    gone=(k>0)&(nz<lim); worn=(k>0)&~gone&(nz<lim+.10)                                   # worn: plating off, ribs left
    ribs=(ga%5==0)|(gz%5==0); body=(k>0)&~gone&(~worn|ribs)
    ghost=gone&(nz>lim-.09)&(dec<.8)&((ga%8==0))                                         # a few bare ribs reach past the edge
    solid=body|ghost
    out_=f(solid&(k==1))>.45; inn=f(solid&(k==2))>.45; rim=f(solid&(k==3))>.40; on=f(solid)>.45; full=f(k>0)>.5
    yy=np.arange(H)[:,None]; seam=(f((k==1)&(u*NA/20%1<.05))>.45)
    M=(out_&~seam)|(inn&~out_&(yy%2==0))
    # rim stays paper but its far edge gets a line
    if solidrim: M=(rim&~f((k==3)&(u*NA/20%1<.06)).__gt__(.45))|((inn|out_)&~rim&(yy%2==0))
    for y in range(0 if solidrim else H):
        for s,e in runs(rim[y]):
            if e-s>=5: M[y,s+1:e-1]=False; M[y,max(s+1,e-3):e]=True
            else: M[y,s:e]=True
    hor=int(H*(.5+.5*math.tan(cam['look'])/cam['fov']))
    T=int(H*tail); A=np.zeros((H+T,W),bool); A[:H]=M; ON=np.zeros_like(A); ON[:H]=on
    # pieces: what is gone, cut in plates, some of it still on the way down
    rs=np.random.RandomState(seed); lab=np.where(gone&(k<3),np.floor(u*80)*100+np.floor(v*7),-1)[SS//2::SS,SS//2::SS]
    for q in np.unique(lab[lab>=0]):
        ys,xs=np.where(lab==q); 
        if len(ys)<4: continue
        dc=np.interp(0,[0],[0]); r=rs.rand()
        if r>.55: continue
        fall=rs.rand()**2.2*H*.50*drop; dx=int(rs.randn()*W*.018); cy,cx=ys.mean(),xs.mean(); sc=rs.choice([.3,.45,.6,.95,1.25],p=[.25,.25,.2,.2,.1])*(1-.35*fall/(H*.42*drop+1e-6)); th=rs.uniform(-.7,.7)
        R2=max(2,(np.ptp(ys)+1)/2*sc); R1=max(3,(np.ptp(xs)+1)/2*sc); y0=int(cy+fall)
        for y in range(int(y0-R2-R1*.5),int(y0+R2+R1*.5)+1):
            if not 0<=y<hor: continue
            for x in range(int(cx+dx-R1*1.3-R2*2),int(cx+dx+R1*1.3+R2*2)+1):
                if 0<=x<W:
                    X=(x-cx-dx)/2; Y=y-y0; p,qv=X*math.cos(th)+Y*math.sin(th),-X*math.sin(th)+Y*math.cos(th)
                    if abs(p)<R1/2 and abs(qv)<R2*.8 and not ON[y,x]: A[y,x]=True
    if sea:
        for y in range(hor,H+T):
            m=y-hor; w=np.zeros(W,bool)
            if m==0: w[:]=True
            elif m%2==0:
                kk=m/40; L=14+70*kk; w=np.sin(np.arange(W)/L*6.28+2.4*math.sin(y*1.7)+y*.9)+.3*np.sin(np.arange(W)/4.3+y*2.7)>-.30+.35*kk
            for s,e in runs(ON[y]): w[max(0,s-2):e+2]=False
            A[y]=np.where(ON[y],A[y],w)
    rows=[]
    for y in range(H+T):
        m=[]
        for s in runs(A[y]):
            if m and s[0]-m[-1][1]<2: m[-1][1]=s[1]
            else: m.append(list(s))
        rows.append([q for q in m if q[1]-q[0]>=2])
    return W,H,hor,rows
B=dict(R=10,wid=4.6,th=.8,roll=0)
V={'A':(1.72,dict(B,wid=3.6,th=1.9,yaw=-.50,pitch=-.06,sink=3.8,dist=17,xoff=1.0,look=.40,fov=.74),.75,1.0,1.0,dict(solidrim=True)),
   'B':(1.5,dict(B,wid=5.0,yaw=-.86,pitch=-.20,sink=3.2,dist=17,xoff=2.55,look=.455,fov=.70),.72,1.15,1.0,{}),
   'C':(1.5,dict(B,wid=5.0,yaw=-.86,pitch=-.20,sink=3.2,dist=17,xoff=2.55,look=.455,fov=.70),1.35,1.5,1.0,dict(seed=8))}
if __name__=='__main__':
    if len(sys.argv)>1:
        H=int(sys.argv[1]); asp,c,b,sp,am,kw=V['A']; W,H,hor,rows=art(H,asp,c,b,sp,am,**kw)
        top=next(i for i,r in enumerate(rows) if r); rows=rows[max(0,top-1):]
        json.dump({'W':W,'line':hor-max(0,top-1),'rows':rows},open('mask.json','w')); print('W',W,'lines',len(rows),'cells',sum(e-s for r in rows for s,e in r)); sys.exit()
    ims=[]
    for n_,(asp,c,b,sp,am,kw) in V.items():
        W,H,hor,rows=art(200,asp,c,b,sp,am,**kw); G=np.full((len(rows),W),255,'uint8')
        for y,r in enumerate(rows):
            for s,e in r: G[y,s:e]=40
        print(n_,W,len(rows),hor,int((G<99).sum())); ims.append(Image.fromarray(G).resize((W*3,len(rows)*6),Image.NEAREST))
    o=Image.new('L',(sum(i.size[0] for i in ims)+40,max(i.size[1] for i in ims)),200); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.size[0]+20
    o.save('decay.png'); print(o.size)
