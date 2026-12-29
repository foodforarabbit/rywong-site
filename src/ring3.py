# the ring in 3D, in letters: exact ray hits on a broken band standing in the sea, seen from the water
from PIL import Image
import numpy as np, json, math, sys
n=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def hsh(a,b,s=0): v=np.sin(a*127.1+b*311.7+s*74.7)*43758.5453; return v-np.floor(v)
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def render(W,H,o,yaw,pitch,roll,R,wid,th,sink,dist,xoff,look,fov,gap=(1.0,.32),up=1.0,SS=3):
    w,h=W*SS,H*SS
    X,Y=np.meshgrid(((np.arange(w)+.5)/w-.5)*W/(2*H)*2,-((np.arange(h)+.5)/h-.5)*2)
    fw=n(np.array([0,math.sin(look),math.cos(look)]));rt=np.array([1.,0,0]);u=np.cross(fw,rt); d=n(fw+fov*(X[...,None]*rt+Y[...,None]*u)); ro=np.array([0,up,0.])
    M=Ry(yaw)@Rx(pitch)@Rz(roll); C=np.array([xoff,sink,dist]); ol=(ro-C)@M; dl=d@M      # ring axis = local z
    best=np.full((h,w),1e9); kind=np.zeros((h,w),int); PA=np.zeros((h,w)); PZ=np.zeros((h,w))
    def gone(a,z):                      # torn end: steps, not a clean cut
        da=(a-gap[0]+np.pi)%(2*np.pi)-np.pi; k=np.floor((z/wid+.5)*9); return np.abs(da)<gap[1]*(.72+.5*hsh(k,3.,1)*(da>0)+.42*hsh(k,8.,2)*(da<=0))
    def add(t,kd,cond):
        P=ol+dl*t[...,None]; a=np.arctan2(P[...,1],P[...,0]); z=P[...,2]; wy=ro[1]+d[...,1]*t
        ok=cond(P)&(t>.05)&(t<best)&~gone(a,z)&(wy>0); best[ok]=t[ok]; kind[ok]=kd; PA[ok]=a[ok]; PZ[ok]=(z if kd<3 else np.hypot(P[...,0],P[...,1])-R)[ok]
    A=(dl[...,:2]**2).sum(-1);B=(ol[:2]*dl[...,:2]).sum(-1)
    for rr,kd in((R+th/2,1),(R-th/2,2)):
        q=B*B-A*((ol[:2]**2).sum()-rr*rr); s=np.sqrt(np.maximum(q,0))
        for sg in(-1,1): add(np.where(q>0,(-B+sg*s)/A,1e9),kd,lambda P:np.abs(P[...,2])<wid/2)
    for sg in(-1,1): add((sg*wid/2-ol[2])/np.where(np.abs(dl[...,2])<1e-6,1e-6,dl[...,2]),3,lambda P:np.abs(np.hypot(P[...,0],P[...,1])-R)<th/2)
    return best,kind,PA,PZ,d,ro,SS
def cells(m,SS): h,w=m.shape; return m.reshape(h//SS,SS,w//SS,SS).mean((1,3))
def runs(b):
    o=[];x=0
    while x<len(b):
        if b[x]:
            s=x
            while x<len(b) and b[x]: x+=1
            o.append([s,x])
        x+=1
    return o
def build(W,H,cam,boat=(.62,30),far=(1.25,1.9),NA=150,NZ=16,name=None,tail=46):
    t,k,a,z,d,ro,SS=render(W,H,None,**cam); R,wid=cam['R'],cam['wid']
    ga=np.floor((a+np.pi)/(2*np.pi)*NA); gz=np.floor((z/wid+.5)*NZ)
    # plates of three sizes on both walls
    p=lambda sa,sz,s:hsh(np.floor(ga/sa),np.floor(gz/sz),s)
    hole=(p(3,3,1)>.93)|(p(2,2,2)>.92)|(p(1,1,3)>.90); win=(p(6,5,4)>.90)&((ga%2==0)|(gz%2==0)); hole&=k<3
    seam=(k<3)&(((a+np.pi)/(2*np.pi)*NA/15%1)<.045)          # a joint every 24 degrees
    on=cells((k>0).astype(float),SS)>.5; near=t/ cam['dist']; T=cells(np.where(k>0,near,0),SS)/np.maximum(cells((k>0).astype(float),SS),.01)
    f=lambda c:cells(c.astype(float),SS)
    outw=f(k==1)>=.5; inn=f(k==2)>.5; rim=f(k==3)>.34; hl=(f(hole|(win&(k<3)))>.55); sm=f(seam)>.45
    y=np.arange(H)[:,None]; lev=np.where(outw,1,2); lev=np.where(T>far[0],lev+1,lev); lev=np.where(T>far[1],lev+1,lev)
    keep=(lev==1)|((lev==2)&(y%2==0))|((lev==3)&(y%3==0))|((lev>=4)&(y%4==0)); M=on&keep&~rim&~sm&~(hl&(lev<=2)); 
    # keep the silhouette hard
    hor=int(round(H/2-H/2*math.tan(-cam['look'])/cam['fov'])); return M,on,hor,k
def finish(M,on,hor,W,H,boat,water):
    rows=[[] for _ in range(H)]
    for y in range(H):
        m=[]
        for s,e in runs(M[y]):
            if m and s-m[-1][1]<2: m[-1][1]=e
            else: m.append([s,e])
        rows[y]=[q for q in m if q[1]-q[0]>=3]
    return rows
def show(M,on,hor,name):
    im=Image.fromarray(np.where(M,30,255).astype('uint8')).resize((M.shape[1]*4,M.shape[0]*8),Image.NEAREST); a=np.asarray(im).copy(); 
    if 0<=hor<M.shape[0]: a[hor*8:hor*8+3]=120
    Image.fromarray(a).save(name)
if __name__=='__main__':
    B=dict(R=10,wid=4.2,th=.7)
    cams={'a':dict(B,yaw=.95,pitch=-.10,roll=0,sink=3.2,dist=15,xoff=1.0,look=.42,fov=.86,gap=(1.15,.30)),
          'b':dict(B,yaw=.70,pitch=-.22,roll=0,sink=1.5,dist=13.5,xoff=2.0,look=.40,fov=.92,gap=(1.3,.30)),
          'c':dict(B,yaw=1.12,pitch=-.16,roll=0,sink=2.6,dist=12.5,xoff=3.2,look=.46,fov=1.0,gap=(1.25,.28)),
          'd':dict(B,yaw=-.80,pitch=-.30,roll=0,sink=.5,dist=14,xoff=-1.5,look=.36,fov=.95,gap=(1.9,.30))}
    for q,c in cams.items(): M,on,hor,k=build(220,150,c); show(M,on,hor,f'c_{q}.png'); print(q,int(M.sum()),hor)
    I=[Image.open(f'c_{q}.png') for q in cams]; w,h=I[0].size; o=Image.new('L',(w*2+20,h*2+20),200)
    for i,x in enumerate(I): o.paste(x,(i%2*(w+20),i//2*(h+20)))
    o.resize((1700,int(1700*o.size[1]/o.size[0])),Image.LANCZOS).save('cams.png')
