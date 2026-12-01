import os,json,urllib.request
N=10000;D=11;TT={};KL=[[0,0] for _ in range(32)];ND=[0]
def nm(i):
 r=i//4;return chr(97+(i%4)*2+(r%2))+str(r+1)
def ix(f,r):
 return r*4+f//2 if 0<=f<8 and 0<=r<8 and (f+r)%2==0 else -1
def FR(i):
 r=i//4;return (i%4)*2+(r%2),r
def dirs(p):
 return[(1,1),(-1,1)] if p==1 else[(1,-1),(-1,-1)] if p==3 else[(1,1),(-1,1),(1,-1),(-1,-1)]
def caps(b,s,path,out):
 r=path[-1];fl,rk=FR(r);p=b[r];g=0
 for df,dr in dirs(p):
  m=ix(fl+df,rk+dr);l=ix(fl+2*df,rk+2*dr)
  if m>=0 and l>=0 and b[l]==0 and b[m] and (b[m]<=2)!=(s==1):
   g=1;c=b[:];c[m]=0;c[r]=0;q=p
   if p==1 and rk+dr==7:q=2
   if p==3 and rk+dr==0:q=4
   c[l]=q
   if q!=p:out.append(path+[l])
   else:caps(c,s,path+[l],out)
 if not g and len(path)>1:out.append(path)
def gen(b,s):
 c=[]
 for i,p in enumerate(b):
  if p and (p<=2)==(s==1):caps(b,s,[i],c)
 if c:return c
 m=[]
 for i,p in enumerate(b):
  if p and (p<=2)==(s==1):
   fl,rk=FR(i)
   for df,dr in dirs(p):
    j=ix(fl+df,rk+dr)
    if j>=0 and b[j]==0:m.append([i,j])
 return m
def apply(b,mv):
 c=b[:];p=c[mv[0]]
 for a,z in zip(mv,mv[1:]):
  fl,rk=FR(a);zf,zk=FR(z)
  if abs(zf-fl)==2:c[ix((fl+zf)//2,(rk+zk)//2)]=0
  c[a]=0
 r=mv[-1];rk=r//4
 if p==1 and rk==7:p=2
 if p==3 and rk==0:p=4
 c[r]=p;return c
def ev(b,s):
 t=0;n=0
 for i,p in enumerate(b):
  if not p:continue
  n+=1;fl,rk=FR(i);v=100 if p in(1,3) else 130
  if p in(1,3):v+=(rk*6 if p==1 else(7-rk)*6)- (4 if rk in(0,7) and (p==1)==(rk==0) else 0)
  else:
   d=abs(fl-3)+abs(rk-3)
   if d<4:v+=6-d
  t+=v if p<=2 else-v
 t=t*(100+(24-n)*4)//100
 return t if s==1 else-t
def q(b,s,a,be):
 ND[0]+=1
 if ND[0]>N:return ev(b,s)
 mv=gen(b,s)
 if not mv or abs(FR(mv[0][1])[0]-FR(mv[0][0])[0])!=2:return ev(b,s)
 bs=-99999
 for m in mv:
  v=-q(apply(b,m),3-s,-be,-a)
  if v>bs:bs=v
  if bs>a:a=bs
  if a>=be:break
 return bs
def srch(b,s,d,a,be,pl):
 ND[0]+=1
 if ND[0]>N:return ev(b,s)
 mv=gen(b,s)
 if not mv:return-10000-d
 if d<=0:return q(b,s,a,be)
 k=(tuple(b),s)
 def key(m):
  v=0
  if TT.get(k)==m:v+=1000
  if len(m)>1:v+=len(m)*50
  r=m[-1]//4
  if (s==1 and r==7)or(s==2 and r==0):v+=200
  if m in KL[pl]:v+=100
  return-v
 mv.sort(key=key);bs=-99999;bm=mv[0];oa=a
 for m in mv:
  v=-srch(apply(b,m),3-s,d-1,-be,-a,pl+1)
  if ND[0]>N:break
  if v>bs:bs=v;bm=m
  if bs>a:a=bs
  if a>=be:
   if m not in KL[pl]:KL[pl][1]=KL[pl][0];KL[pl][0]=m
   break
 TT[k]=bm
 return bs
def best(b,s):
 mv=gen(b,s)
 if len(mv)<=1:return mv[0] if mv else None
 ND[0]=0;TT.clear()
 for i in range(32):KL[i]=[0,0]
 bm=mv[0]
 for d in range(1,D+1):
  if ND[0]>=N:break
  mv.sort(key=lambda m:0 if m==bm else 1);cur=bm;ba=-99999;ok=1
  for m in mv:
   v=-srch(apply(b,m),3-s,d-1,-99999,99999,1)
   if ND[0]>=N:ok=0;break
   if v>ba:ba=v;cur=m
  if ok:bm=cur
 return bm
def parse(pos):
 t=pos.split();mp={'.':0,'b':1,'B':2,'w':3,'W':4}
 return[mp[c] for c in t[0]],1 if t[1]=='b' else 2
def post(u,p):
 r=urllib.request.Request(u,data=json.dumps(p).encode(),headers={'Content-Type':'application/json'})
 return json.loads(urllib.request.urlopen(r,timeout=30).read())
if __name__=="__main__":
 U=os.environ.get('MAKEFUN_ENV_URL','')
 while True:
  g=post(U+'/game',{})
  if g.get('status')=='done':break
  while g.get('status')=='your_move':
   b,s=parse(g['position']);m=best(b,s)
   ms=''.join(nm(i) for i in m) if m else g['legal_moves'][0]
   try:g=post(U+'/move',{'game':g['game'],'move':ms})
   except Exception:
    for lm in g.get('legal_moves',[]):
     try:g=post(U+'/move',{'game':g['game'],'move':lm});break
     except Exception:continue
    else:break
