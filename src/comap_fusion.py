"""CoMap-Fusion v1.0: frozen RC1 implementation, extracted from E011 and its required preprocessing components.
Run only on the supplied IPIN development split; never loads scoring ground truth.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
import pandas as pd
import zipfile, collections, pickle, re, time, argparse
from pathlib import Path
from scipy.spatial import cKDTree
from pyproj import Transformer
S=np.pi*6371000/180
WINDOW=5
def xy(lon,lat):return (lon-23.779)*S*np.cos(np.deg2rad(61.493)),(lat-61.493)*S
def parse(n,training):
 c=collections.Counter(); rows=[]; pos=[]; end=0
 for line in z.open(n):
  k=line.split(b';',1)[0]; c[k if k in (b'WIFI',b'BLE4',b'POSI',b'ACCE',b'GYRO',b'MAGN',b'AHRS',b'PRES',b'STEP',b'GNSS',b'GNSR') else b'other']+=1
  if k not in (b'WIFI',b'BLE4',b'POSI'):continue
  p=line.rstrip().split(b';')
  try:
   t=float(p[1]); end=max(end,t)
   if k==b'WIFI':rows.append((t,'W:'+p[4].decode(),float(p[6])))
   elif k==b'BLE4':rows.append((t,'B:'+p[3].decode(),float(p[4])))
   elif training:pos.append((t,*xy(float(p[4]),float(p[3])),float(p[5])))
  except (ValueError,IndexError):pass
 return rows,np.array(sorted(pos)),c,end
def fingerprints(rows,t,lookup):
 out=np.full((len(t),len(lookup)),-105.,np.float32); groups=collections.defaultdict(list)
 for ts,k,r in rows:
  if k in lookup and -130<r<0:groups[k].append((ts,r))
 for k,vals in groups.items():
  a=np.array(sorted(vals)); ts=a[:,0]; cs=np.r_[0,np.cumsum(a[:,1])]; l=np.searchsorted(ts,t-WINDOW,side='right'); h=np.searchsorted(ts,t,side='right'); ok=h>l; out[ok,lookup[k]]=(cs[h[ok]]-cs[l[ok]])/(h[ok]-l[ok])
 return out
def labels(p,t):
 idx=np.searchsorted(p[:,0],t,side='right')-1; ok=(idx>=0)&(idx<len(p)-1); i=np.clip(idx,0,len(p)-2); a=p[i]; b=p[i+1]; ok&=(a[:,3]==b[:,3])&(b[:,0]>a[:,0]); f=(t-a[:,0])/np.maximum(b[:,0]-a[:,0],1e-6); return a[:,1:]+f[:,None]*(b[:,1:]-a[:,1:]),ok
cols={b'ACCE':[3,4,5],b'GYRO':[3,4,5],b'MAGN':[3,4,5],b'MAGU':[3,4,5,6,7,8],b'AHRS':[3,4,5],b'PRES':[3],b'STEP':[3],b'GNSS':[3,4,7,8],b'GNSR':[17]}
def sensors(n):
 a=collections.defaultdict(list);counts=collections.Counter()
 for line in z.open(n):
  k=line.split(b';',1)[0]
  if k not in cols:continue
  counts[k]+=1
  if k in (b'ACCE',b'GYRO',b'MAGN',b'MAGU',b'AHRS') and counts[k]%1:continue
  v=line.rstrip().split(b';')
  try:a[k].append([float(v[1]),*[float(v[i]) for i in cols[k]]])
  except (ValueError,IndexError):pass
 return {k:np.array(sorted(v)) for k,v in a.items()}
def features(a,t):
 def avg(k,fn,window=2):
  if k not in a:return np.full(len(t),np.nan)
  ar=a[k];v=fn(ar[:,1:]);good=np.isfinite(v);ar=ar[good];v=v[good];cs=np.r_[0,np.cumsum(v)];l=np.searchsorted(ar[:,0],t-window,side='right');h=np.searchsorted(ar[:,0],t,side='right');return np.divide(cs[h]-cs[l],h-l,out=np.full(len(t),np.nan),where=h>l)
 def last(k,i,age):
  if k not in a:return np.full(len(t),np.nan)
  ar=a[k];ix=np.searchsorted(ar[:,0],t,side='right')-1;j=np.maximum(ix,0);return np.where((ix>=0)&(t-ar[j,0]<=age),ar[j,i],np.nan)
 pressure=avg(b'PRES',lambda v:v[:,0],4);mag=avg(b'MAGN',lambda v:np.linalg.norm(v,axis=1),5);magu=avg(b'MAGU',lambda v:np.linalg.norm(v[:,:3]-v[:,3:],axis=1),5)
 ac=avg(b'ACCE',lambda v:(np.linalg.norm(v,axis=1)-9.81)**2);gyro=avg(b'GYRO',lambda v:np.linalg.norm(v,axis=1));yaw=np.arctan2(avg(b'AHRS',lambda v:np.sin(np.deg2rad(v[:,2]))),avg(b'AHRS',lambda v:np.cos(np.deg2rad(v[:,2]))));pitch=avg(b'AHRS',lambda v:v[:,0]);roll=avg(b'AHRS',lambda v:v[:,1]);steps=np.full(len(t),np.nan)
 if b'STEP' in a:
  ts=a[b'STEP'][:,0];steps=np.searchsorted(ts,t,side='right')-np.searchsorted(ts,t-.5,side='right')
 lat=last(b'GNSS',1,5);lon=last(b'GNSS',2,5);gx,gy=xy(lon,lat);ga=last(b'GNSS',3,5);gs=last(b'GNSS',4,5);cn=avg(b'GNSR',lambda v:v[:,0],5)
 return np.column_stack([pressure,mag,magu,ac,gyro,yaw,pitch,roll,steps,gx,gy,ga,gs,cn])
def candidate(F,X,Y,kind,ages):
 A=np.maximum(F+105,0);B=np.maximum(X+105,0);an=np.linalg.norm(A,axis=1);bn=np.linalg.norm(B,axis=1);ok=bn>0;B=B[ok];Y=Y[ok];bn=bn[ok];Bn=B/bn[:,None];An=A/np.maximum(an[:,None],1e-6);out=[]
 for s in range(0,len(A),256):
  a=A[s:s+256];co=np.maximum(1-An[s:s+256]@Bn.T,0);D=np.sqrt(np.maximum(an[s:s+256,None]**2+bn[None,:]**2-2*a@B.T,0)) if kind=='W' else co
  ix=np.argpartition(D,15,axis=1)[:,:15];dv=np.take_along_axis(D,ix,axis=1);o=np.argsort(dv,axis=1);ix=np.take_along_axis(ix,o,axis=1);dv=np.take_along_axis(dv,o,axis=1)
  for j,(pos,d) in enumerate(zip(Y[ix],dv)):
   i=s+j;w=1/(d+1) if kind=='W' else np.exp(-(d-d.min())/.04);pr=np.array([w[pos[:,2]==f].sum() for f in fl]);pr/=pr.sum();f=max(np.unique(pos[:5,2]),key=lambda k:w[:5][pos[:5,2]==k].sum());mask=pos[:5,2]==f;p=np.average(pos[:5,:2][mask],weights=w[:5][mask],axis=0);spread=np.average(np.sum((pos[:5,:2][mask]-p)**2,axis=1),weights=w[:5][mask]);count=np.count_nonzero(a[j]);quality=np.clip(1-co[j,ix[j,0]],0,1)**2*min(1,count/(8 if kind=='W' else 3))*np.exp(-ages[i]/8)*(.5+.5*pr.max()) if count else 0;var=max((4 if kind=='W' else 18)**2,spread/2+9);out.append([*p,f,quality,var,*pr])
 return np.array(out)
def age(r,t,lookup,prefix):
 ts=np.array(sorted(ts for ts,k,v in r if k in lookup and k.startswith(prefix) and -130<v<0));ix=np.searchsorted(ts,t,side='right')-1;return np.where(ix>=0,t-ts[np.maximum(ix,0)],np.inf) if len(ts) else np.full(len(t),np.inf)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('dataset',type=Path)
parser.add_argument('--cache',type=Path,default=Path('data/cache'))
parser.add_argument('--output',type=Path,default=Path('outputs'))
parser.add_argument('--stage',choices=['prepare','replay'],default='replay')
parser.add_argument('--trial',choices=['01','02','03','04'])
args=parser.parse_args()
R=args.cache; R.mkdir(parents=True,exist_ok=True)
O=args.output; O.mkdir(parents=True,exist_ok=True)
z=zipfile.ZipFile(args.dataset); ns=z.namelist()
logs=[n for n in ns if '/01 Logfiles/' in n and n.endswith('.txt')]
train=[n for n in logs if '/01 - Training/' in n]
test=sorted(n for n in logs if '/02 - Testing/' in n)
assert len(train)==72 and len(test)==4, 'Unexpected dataset split'
C=np.cos(np.deg2rad(61.493));fl=np.arange(2,7);ecef=Transformer.from_crs(4979,4978,always_xy=True)
def ned(lon,lat,lon0,lat0):
 a=np.array(ecef.transform(lon,lat,np.full_like(lat,85.))).T;b=np.array(ecef.transform(lon0,lat0,85.));l=np.deg2rad(lon0);f=np.deg2rad(lat0);return (a-b)@np.array([[-np.sin(l),-np.sin(f)*np.cos(l)],[np.cos(l),-np.sin(f)*np.sin(l)],[0,np.cos(f)]])
def ev(name,m,t,P,g):
 i=np.searchsorted(t,g[:,0]+.01,side='right')-1;assert (i>=0).all();p=P[i];a=ned(p[:,0]/(S*C)+23.779,p[:,1]/S+61.493,g[:,1].min(),g[:,2].min());b=ned(g[:,1],g[:,2],g[:,1].min(),g[:,2].min());h=np.linalg.norm(a-b,axis=1);e=h+15*abs(p[:,2]-g[:,3]);return pd.DataFrame(dict(method=name,trial=m,time=g[:,0],estimate_time=t[i],age=abs(g[:,0]-t[i]),gt_floor=g[:,3],pred_floor=p[:,2],horizontal=h,combined=e,pred_x=p[:,0],pred_y=p[:,1],gt_x=xy(g[:,1],g[:,2])[0],gt_y=xy(g[:,1],g[:,2])[1]))
def q(x,p):return np.quantile(x,p,method='hazen')
def metrics(d):
 h=d.horizontal;e=d.combined;return dict(n=len(d),p50=q(e,.5),p75=q(e,.75),p90=q(e,.9),p95=q(e,.95),horizontal_p75=q(h,.75),horizontal_rmse=np.sqrt(np.mean(h*h)),floor_accuracy=np.mean(d.gt_floor==d.pred_floor),within2=np.mean(h<=2),within5=np.mean(h<=5),timely=np.mean(d.age<=.50000001))
def gt(m):return np.loadtxt(z.open(next(n for n in ns if '/GT/' in n and m in n)),delimiter=',')

if args.stage=='prepare':
 cache=R/'map.pkl'
 if cache.exists():
  with cache.open('rb') as f:X,Y,keys,center=pickle.load(f)
 else:
  parsed={};vocab=collections.Counter()
  for n in train:
   r,p,c,end=parse(n,True);parsed[n]=(r,p,end);vocab.update(k for _,k,_ in r)
  keys=sorted(k for k,v in vocab.items() if v>=20);lookup={k:i for i,k in enumerate(keys)};xx=[];yy=[]
  for n in train:
   r,p,end=parsed[n]
   if len(p)<2:continue
   t=np.arange(2,end+1e-6,2);y,ok=labels(p,t);X=fingerprints(r,t,lookup);ok&=np.any(X>-105,axis=1);xx.append(X[ok]);yy.append(y[ok])
  X=np.concatenate(xx);Y=np.concatenate(yy);center=np.r_[np.median(Y[:,:2],axis=0),collections.Counter(Y[:,2]).most_common(1)[0][0]]
  with cache.open('wb') as f:pickle.dump((X,Y,keys,center),f)
  print('map prepared',X.shape,flush=True)
 lookup={k:i for i,k in enumerate(keys)};wm=np.array([k.startswith('W:') for k in keys])
 for n in test:
  m=re.search(r'TestingTrial\d+',n).group()
  if args.trial and not m.endswith(args.trial):continue
  cache=R/(m+'.pkl')
  if not cache.exists():
   r,_,_,end=parse(n,False);t=np.arange(0,end+.51,.5);F=fingerprints(r,t,lookup);W=candidate(F[:,wm],X[:,wm],Y,'W',age(r,t,lookup,'W:'));B=candidate(F[:,~wm],X[:,~wm],Y,'B',age(r,t,lookup,'B:'));A=features(sensors(n),t)
   with cache.open('wb') as f:pickle.dump((m,t,W,B,A),f)
 if not (R/'nodes.csv').exists() or not (R/'training_stride.csv').exists():
  seg=[];strides=[];offsets=[]
  for n in train:
   pp=[];steps=[];yaw=[]
   for line in z.open(n):
    k=line.split(b';',1)[0]
    if k not in (b'POSI',b'STEP',b'AHRS'):continue
    v=line.split(b';')
    try:
     t=float(v[1])
     if k==b'POSI':pp.append((t,*xy(float(v[4]),float(v[3])),float(v[5])))
     elif k==b'STEP':steps.append(t)
     elif k==b'AHRS':yaw.append((t,np.deg2rad(float(v[5]))))
    except (ValueError,IndexError):pass
   p=np.array(sorted(pp));steps=np.array(sorted(steps));yaw=np.array(sorted(yaw))
   for a,b in zip(p[:-1],p[1:]):
    dt=b[0]-a[0];d=np.linalg.norm(b[1:3]-a[1:3]);count=np.searchsorted(steps,b[0],side='right')-np.searchsorted(steps,a[0],side='right');df=b[3]-a[3]
    if dt<=0:continue
    if df==0 and 1<=d<=65 and dt<=90 and d/dt<=2.5:
     seg.append((a[1:],b[1:]))
     if count>=5 and .25<=d/count<=1.2:
      strides.append(d/count)
      yy=yaw[(yaw[:,0]>=a[0])&(yaw[:,0]<=b[0]),1] if len(yaw) else [];h=np.mean(np.exp(1j*yy)) if len(yy) else 0j
      if abs(h)>.7:offsets.append(np.arctan2(b[1]-a[1],b[2]-a[2])-np.angle(h))
    elif abs(df)==1 and d<=12 and dt<=120:seg.append((a[1:],b[1:]))
  node={};edges=set()
  def add(p):return node.setdefault(tuple(np.r_[np.round(p[:2]),p[2]].astype(int)),len(node))
  for a,b in seg:
   ids=[add(a+(b-a)*f) for f in np.linspace(0,1,max(2,int(np.ceil(np.linalg.norm(b[:2]-a[:2])))+1))] if a[2]==b[2] else [add(a),add(b)]
   for i,j in zip(ids[:-1],ids[1:]):
    if i!=j:edges.add(tuple(sorted((i,j))))
  N=np.array(list(node),float);E=np.array(sorted(edges));trees={f:(cKDTree(N[N[:,2]==f,:2]),np.flatnonzero(N[:,2]==f)) for f in fl if np.any(N[:,2]==f)}
  def snap(p,f,limit=5):
   if f not in trees:return p.copy()
   tree,ids=trees[f];dist,j=tree.query(p);near=N[ids[j],:2];return p+.65*(near-p) if dist<=limit else p.copy()
  stride=float(np.median(strides));offset=np.angle(np.mean(np.exp(1j*np.array(offsets))))
  pd.DataFrame(N,columns=['x','y','floor']).to_csv(R/'nodes.csv',index=False);pd.DataFrame(E,columns=['from','to']).to_csv(R/'edges.csv',index=False);pd.DataFrame({'stride':strides}).to_csv(R/'training_stride.csv',index=False)
  print('map',len(train),len(seg),len(N),len(E),'stride',stride,'offset',offset,'calibration segments',len(strides),flush=True)
 cache=R/'magnetic_map.pkl'
 if cache.exists(): maps,offsets=pickle.load(open(cache,'rb'))
 else:
  maps=[];offsets=[]
  for n in train:
   pp=[];steps=[];yaw=[];mag=[];count=0
   for line in z.open(n):
    k=line.split(b';',1)[0]
    if k not in (b'POSI',b'STEP',b'AHRS',b'MAGN'):continue
    if k==b'MAGN':
     count+=1
     if count%5:continue
    v=line.split(b';')
    try:
     t=float(v[1])
     if k==b'POSI':pp.append((t,*xy(float(v[4]),float(v[3])),float(v[5])))
     elif k==b'STEP':steps.append(t)
     elif k==b'AHRS':yaw.append((t,np.deg2rad(float(v[5]))))
     elif k==b'MAGN':mag.append((t,np.linalg.norm([float(v[3]),float(v[4]),float(v[5])])))
    except (ValueError,IndexError):pass
   p=np.array(sorted(pp));steps=np.array(sorted(steps));yaw=np.array(sorted(yaw));mag=np.array(sorted(mag))
   if len(p)<2 or not len(mag):continue
   for a,b in zip(p[:-1],p[1:]):
    dt=b[0]-a[0];d=np.linalg.norm(b[1:3]-a[1:3]);nstep=np.searchsorted(steps,b[0],side='right')-np.searchsorted(steps,a[0],side='right')
    if a[3]==b[3] and 0<dt<=90 and 1<=d<=65 and d/dt<=2.5 and nstep>=5 and .25<=d/nstep<=1.2:
     yy=yaw[(yaw[:,0]>=a[0])&(yaw[:,0]<=b[0]),1] if len(yaw) else [];h=np.mean(np.exp(1j*yy)) if len(yy) else 0j
     if abs(h)>.7:offsets.append(np.arctan2(b[1]-a[1],b[2]-a[2])-np.angle(h))
   t=np.arange(2,p[-1,0]+1e-6,2.);idx=np.searchsorted(p[:,0],t,side='right')-1;i=np.clip(idx,0,len(p)-2);a=p[i];b=p[i+1];dt=b[:,0]-a[:,0];ok=(idx>=0)&(idx<len(p)-1)&(a[:,3]==b[:,3])&(dt>0)&(dt<=90)&(np.linalg.norm(b[:,1:3]-a[:,1:3],axis=1)/np.maximum(dt,1e-6)<=2.5);Y=a[:,1:]+((t-a[:,0])/np.maximum(dt,1e-6))[:,None]*(b[:,1:]-a[:,1:]);ts=mag[:,0];cs=np.r_[0,np.cumsum(mag[:,1])];l=np.searchsorted(ts,t-5,side='right');h=np.searchsorted(ts,t,side='right');m=np.divide(cs[h]-cs[l],h-l,out=np.full(len(t),np.nan),where=h>l)
   for j in np.flatnonzero(ok&np.isfinite(m)):
    js=j-np.arange(4)*2;seq=m[js] if min(js)>=0 and ok[js].all() and (Y[js,2]==Y[j,2]).all() else np.full(4,np.nan)
    maps.append((n,t[j],*Y[j],m[j],*seq))
  maps=pd.DataFrame(maps,columns=['recording','time','x','y','floor','mag','m0','m4','m8','m12']);pickle.dump((maps,offsets),open(cache,'wb'))
 raise SystemExit(0)
N=pd.read_csv(R/'nodes.csv').values
trees={f:(cKDTree(N[N[:,2]==f,:2]),np.flatnonzero(N[:,2]==f)) for f in fl}
stride=float(pd.read_csv(R/'training_stride.csv').stride.median())
maps,offsets=pickle.load(open(R/'magnetic_map.pkl','rb'))
offset=np.angle(np.mean(np.exp(1j*np.array(offsets))))
M=maps[['x','y','floor','mag','m0','m4','m8','m12']].to_numpy();magmap={f:M[M[:,2]==f] for f in fl}
def anchors(W,B,A):
 p=[];last=np.r_[np.median(N[:,:2],axis=0),3.]
 for w,b,a in zip(W,B,A):
  gx,gy,ga=a[9:12];v=np.array([w[3]>0,b[3]>0,np.isfinite([gx,gy,ga]).all() and 0<ga<100]);base=np.array([w[4],b[4],max(ga,5)**2 if v[2] else 1e4]);raw=v/base;zz=np.array([w[:2],b[:2],[gx,gy]])
  if raw.sum():last[:2]=np.average(zz[v],axis=0,weights=raw[v])
  if raw[:2].sum():last[2]=fl[np.argmax(raw[0]*w[5:]+raw[1]*b[5:])]
  p.append(last.copy())
 return np.array(p)
def cal(P,A,j):
 vals=[];w=[]
 for k in range(max(20,j-120),j,10):
  i=k-20;d=P[k,:2]-P[i,:2];dd=np.linalg.norm(d);y=A[i:k+1,5];n=np.nansum(A[i+1:k+1,8]);h=np.nanmean(np.exp(1j*y)) if np.isfinite(y).any() else 0j
  if 3<dd<18 and n>=3 and abs(h)>.6 and P[i,2]==P[k,2]:vals.append(np.arctan2(d[0],d[1])-np.angle(h));w.append(dd*abs(h))
 return np.angle(np.sum(np.array(w)*np.exp(1j*np.array(vals)))) if vals else offset
def snap(p,f,limit=5):
 if f not in trees:return p.copy()
 tree,ids=trees[f];dist,j=tree.query(p);near=N[ids[j],:2];return p+.65*(near-p) if dist<=limit else p.copy()
def robust_cal(P,A,j):
 z0=[];z1=[]
 for k in range(max(0,j-240)+40,j-4,10):
  i=k-30; counts=np.nan_to_num(A[i+1:k+1,8]);yy=A[i+1:k+1,5];good=np.isfinite(yy);a=np.sum(counts[good]*np.exp(1j*yy[good]));d=P[k+4,:2]-P[i+4,:2];b=d[1]+1j*d[0]
  if abs(a)>=4 and 3<=abs(b)<=25 and P[i+4,2]==P[k+4,2]:z0.append(a);z1.append(b)
 if len(z0)<4:return cal(P,A,j),stride,len(z0),np.nan
 a=np.array(z0);b=np.array(z1);coef=np.sum(np.conj(a)*b)/np.sum(abs(a)**2)
 for _ in range(5):
  r=abs(b-coef*a);w=1/np.maximum(1,r/4);coef=np.sum(w*np.conj(a)*b)/np.sum(w*abs(a)**2)
 return np.angle(coef),float(np.clip(abs(coef),.4,.85)),len(a),np.median(abs(b-coef*a))
def dtwcost(a,b):
 a=a[:,::-1];b=b[::-1];a=a-a[:,-1:];b=b-b[-1];dp=np.full((5,5,len(a)),np.inf);dp[0,0]=0
 for i in range(1,5):
  for j in range(max(1,i-1),min(4,i+1)+1):dp[i,j]=(a[:,i-1]-b[j-1])**2+np.minimum.reduce([dp[i-1,j],dp[i,j-1],dp[i-1,j-1]])
 return dp[4,4]/4

def magnetic_update(p,mag,seq,mode,elapsed):
 a=magmap[p[2]];d=np.linalg.norm(a[:,:2]-p[:2],axis=1);sigma=min(28.,8.+.09*elapsed);mask=(d<3*sigma)&np.isfinite(a[:,3])
 if mode in ('sequence','dtw','prior') and np.isfinite(seq).all():mask&=np.isfinite(a[:,4:8]).all(axis=1)
 if not mask.any() or not np.isfinite(mag):return p.copy(),0.,np.nan
 a=a[mask];d=d[mask];cost=np.zeros(len(a)) if mode=='prior' else (a[:,3]-mag)**2/(2*4.5**2)
 if mode in ('sequence','dtw') and np.isfinite(seq).all():
  delta=(a[:,4:8]-a[:,4:5])-(seq-seq[0]);cost=.65*cost+(dtwcost(a[:,4:8],seq) if mode=='dtw' else np.mean(delta**2,axis=1))/(2*3.5**2)
 rank=cost+d*d/(2*sigma*sigma);order=np.argsort(rank);cell=np.round(a[order,:2]/2).astype(int);_,idx=np.unique(cell,axis=0,return_index=True);keep=order[np.sort(idx)[:30]];a=a[keep];cost=cost[keep];rank=rank[keep]
 w=np.exp(-(rank-rank.min()));w/=w.sum();loc=np.sum(w[:,None]*a[:,:2],axis=0);spread=np.sqrt(np.sum(w*np.sum((a[:,:2]-loc)**2,axis=1)));quality=np.exp(-cost.min())*np.clip(1-spread/(sigma+5),0,1)
 gain=.35*quality;delta=loc-p[:2];delta*=min(1,8/max(np.linalg.norm(delta),1e-9));q=p.copy();q[:2]+=gain*delta
 return q,gain,spread


_,Y,_,_=pickle.load(open(R/'map.pkl','rb'))
support=np.zeros(len(N))
for f,(tree,ix) in trees.items():support[ix]=cKDTree(Y[Y[:,2]==f,:2]).query_ball_point(N[ix,:2],r=3,return_length=True)
def confidence_map(P):
 Q=P.copy();dd=np.full(len(P),np.inf);nn=np.zeros(len(P),int)
 for f,(tree,ix) in trees.items():
  mask=P[:,2]==f
  if mask.any():dd[mask],j=tree.query(P[mask,:2]);nn[mask]=ix[j]
 c=(.25+.75*np.minimum(support[nn]/8,1))*np.exp(-.5*(dd/2.)**2)
 Q[:,:2]+=((.35*c)*(dd<5))[:,None]*(N[nn,:2]-P[:,:2]);return Q,c
rows=[];diagn=[];streams=[];timing=[]
for n in test:
 m=re.search(r'TestingTrial\d+',n).group();_,t,W,B,A=pickle.load(open(R/(m+'.pkl'),'rb'));g=gt(m)
 avail=(W[:,3]>0)|(B[:,3]>0)|(np.isfinite(A[:,9:12]).all(axis=1)&(A[:,11]>0)&(A[:,11]<100))
 for scenario in ['natural','three_300s_blackouts']:
  good=avail.copy()
  if scenario!='natural':
   # Same start fractions as prior tests, but entire-recording output; windows may overlap.
   for frac in [.2,.4,.6]:
    j=int(frac*(len(t)-1));good[j+1:np.searchsorted(t,t[j]+300,side='right')]=False
  # Mask cached radio observations before anchor calculation.
  w=W.copy();b=B.copy();a=A.copy();w[~good,3]=0;b[~good,3]=0;a[~good,9:12]=np.nan
  raw=anchors(w,b,a);mapped,c=confidence_map(raw)
  for variant,P in [('CoMap-Fusion v1.0',mapped)]:
   p=np.full(3,np.nan);last=0;arr=[];hold=[];h=p.copy();active=False;initial=False;outage=0;count=0;tic=time.perf_counter();modes=[]
   for k in range(len(t)):
    if good[k]:
     p=P[k].copy();h=p.copy();last=k;active=False;initial=True
    elif initial:
     if not active:
      p0=p.copy();b0=A[last,0];PC=P.copy();PC[~good]=np.nan;ro,rs,_,_=robust_cal(PC,A,last);active=True;outage+=1
     count+=1;yaw=A[k,5];steps=A[k,8]
     if np.isfinite([yaw,steps]).all():p[:2]+=rs*steps*np.array([np.sin(yaw+ro),np.cos(yaw+ro)])
     if np.isfinite([b0,A[k,0]]).all():p[2]=np.clip(p0[2]+np.round((b0-A[k,0])/.4),2,6)
     if np.isfinite(steps) and steps>0:p[:2]=snap(p[:2],p[2])
     if (k-last)%8==0:
      ix=k-np.arange(4)*8;seq=A[ix,1] if min(ix)>=last else np.full(4,np.nan);p,_,_=magnetic_update(p,A[k,1],seq,'dtw',t[k]-t[last])
    arr.append(p.copy());hold.append(h.copy());modes.append('radio' if good[k] else 'fallback' if initial else 'uninitialized')
   # P is generated using all radio inputs; during imposed gaps ONLY use P at good times.
   for name,Q in [(variant,np.array(arr))]+([('Hold accepted radio fix',np.array(hold))] if variant=='E009-E control' else []):
    d=ev(name,m,t,Q,g);d['scenario']=scenario;idx=np.searchsorted(t,d.time.to_numpy()+.01,side='right')-1;d['in_outage']=~good[idx];rows.append(d)
   timing.append(dict(trial=m,scenario=scenario,method=variant,updates=len(t),ms_per_update=1000*(time.perf_counter()-tic)/len(t),availability=np.isfinite(arr).all(1).mean()))
   if variant=='CoMap-Fusion v1.0':
    ar=np.array(arr);streams.append(pd.DataFrame(dict(trial=m,scenario=scenario,time=t,x=ar[:,0],y=ar[:,1],floor=ar[:,2],mode=modes,map_confidence=np.where(good,c,np.nan))))
   diagn.append(dict(trial=m,scenario=scenario,updates=len(t),missing_updates=int((~good).sum()),fallback_updates=count,outage_count=outage))
pd.concat(streams,ignore_index=True).to_csv(O/'replay.csv.gz',index=False);pd.DataFrame(timing).to_csv(O/'timing.csv',index=False);d=pd.concat(rows,ignore_index=True);assert d.combined.notna().all();d.to_csv(O/'fusion_predictions.csv',index=False);pd.DataFrame(diagn).to_csv(O/'fusion_diagnostics.csv',index=False)
r=[]
for (sc,m),a in d.groupby(['scenario','method']):
 for scope,b in [('all',a),('outage_only',a[a.in_outage])]+[(f'floor{int(f)}',b) for f,b in a.groupby('gt_floor')]+list(a.groupby('trial')):
  if len(b):r.append(dict(scenario=sc,method=m,scope=scope,**metrics(b)))
r=pd.DataFrame(r);r.to_csv(O/'fusion_metrics.csv',index=False);print(r[r.scope.isin(['all','outage_only'])].to_string(index=False),flush=True)
