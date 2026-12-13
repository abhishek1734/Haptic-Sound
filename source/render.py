import numpy as np, json,re,wave,hashlib
from scipy.signal import butter,sosfilt,resample_poly
from pathlib import Path
from scipy.spatial.distance import pdist,squareform
rate=48000
def filt(y,l,h):
 return sosfilt(butter(2,[l,h],fs=rate,btype='bandpass',output='sos'),y)
def render(i,recipe):
 rng=np.random.default_rng(30277+i)
 y=np.zeros(rate*3);end=0
 for k,layer in enumerate(recipe.split('+')):
  mode=layer[0];d,seq=layer[1:].split(':');d=int(d)
  seq,_,gap=seq.partition('@');seq,_,bend=seq.partition('/');bend=float(bend or 0)
  for j,hz in enumerate(seq.split(',')):
   f=float(hz);start=int(48*(j*int(gap or 0)+k*3))
   t=np.arange(d*48)/48;q=t/d
   noise=rng.standard_normal(len(q))
   def osc(r=1,drop=0):
    freq=f*r*2**((bend*(q if mode in 'haszr' else 1-np.exp(-q*4))+drop*np.exp(-q*11))/12)
    return np.sin(np.cumsum(freq)*np.pi/24000)
   def env(rise,fall):return -np.expm1(-t/rise)*np.exp(-q*fall)
   if mode=='w':
    a=(osc(1,5)+.62*osc(1.68,3)*np.exp(-q*3)+.35*osc(2.79))*env(.22,6)+filt(noise,460,2900)*env(.12,21)
   if mode=='t':a=(osc(1,2)+.47*osc(2.32)+.24*osc(3.86)+.68*filt(noise,1800,7820))*env(.08,8)
   if mode=='k':a=(osc(1,8)+.38*osc(2.1))*env(.15,7)+filt(noise,f*1.6,5320)*env(.06,19)*2.1
   if mode=='p':a=(osc(1,16)+.19*osc(2,21))*env(.84,6)
   if mode=='b':a=(osc()+.14*osc(2)+.065*osc(3))*env(1.5,5)
   if mode=='x':a=np.tanh(1.7*osc(1,1.5)+.31*osc(2))*env(2,4.5)
   if mode=='h':a=(osc()+.52*osc(1.009)+.4*osc(1.5)+.23*osc(2))*env(d*.125,4)*np.sin(np.pi*q)**.65
   if mode=='g':a=(osc()+.58*osc(2.015)*np.exp(-q*4)+.21*osc(3.47)+.18*osc(5.08)*np.exp(-q*9))*env(.85,5.2)
   if mode=='r':a=sum(np.sin(np.cumsum(np.round((f*2**(bend*np.floor(q*9)/108))/4)*4)*np.pi*n/24000)/n for n in [1,3,5,7] if n*f*max(1,2**(bend/12))<18000)*env(.38,3)*(1-q)
   if mode=='z':a=np.tanh(2*osc()+osc(1.034)+.4*osc(3))*(.65+.35*np.cos(t*.27))*env(2,2.3)*(1-q)
   if mode=='q':a=filt(noise,f*.5,f*1.55)*env(.1,9)
   if mode=='f':
    a=filt(noise,f*.42,f*1.55)*env(1.8,3.4)*(.25+np.interp(q,np.linspace(0,1,23),rng.random(23))**2)
   if mode=='a':
    lo,hi=filt(noise,f*.18,f*.82),filt(noise,f*.8,f*2.3)
    cross=q if bend>0 else 1-q
    a=((1-cross)*lo+cross*hi+.22*osc(.74))*np.sin(np.pi*q)**(1.2+(i%4)*.42)
   if mode=='s':
    a=filt(noise,f*.55,f*1.7)*np.sin(np.pi*q)**2*.35
    for l in range(12):
     u=q-rng.uniform(.01,.75)
     a+=np.sin(t*np.pi/500*f*rng.choice([.5,.75,1,1.25,1.5,2]))*np.exp(-u.clip(0)*17)*np.clip(u*240,0,1)*.35
   a*=np.minimum(1,(1-q)*9)
   a/=max(np.max(abs(a)),1e-6)
   y[start:start+len(a)]+=a*(.78**k)*(.9+.1*j/max(1,len(seq.split(','))-1))
   end=max(end,start+len(a))
 if i==155:end=57600
 y=filt(y[:end],80,13000);y[:6]*=np.linspace(0,1,6);y[-80:]*=np.linspace(1,0,80)
 def level(y):
  w=filt(y,220,12400)+.35*filt(y,1550,12400)
  c=np.cumsum(np.pad(w*w,(3360,0)))
  return np.sqrt(np.max(c[3360:]-c[:-3360])/3360)
 target=.053 if i not in [8,16,30,44,49,156,204,244] else .045
 for _ in range(4):
  y*=target/level(y)
  if max(abs(y))<.7:break
  y=.7*np.tanh(y/.7)
 peak=max(abs(resample_poly(y,4,1)));assert peak<.88 and np.isfinite(y).all()
 return y,20*np.log10(level(y)),peak
def features(y):
 # Compare both absolute and duration-normalized time-frequency patterns.
 spectra=[]
 for scale in [1,2]:
  win=768*scale
  a=np.pad(y,(win//2,win//2))
  b=np.lib.stride_tricks.sliding_window_view(a,win)[::240]
  f=np.abs(np.fft.rfft(b*np.hanning(win),axis=1))[:,:100*scale]**.68
  for grid in [np.arange(80),np.linspace(0,len(f)-1,48).astype(int)]:
   v=np.pad(f,((0,80),(0,0)))[grid].flatten()
   spectra.append(v/np.linalg.norm(v))
 return np.concatenate(spectra).astype('f')
brief=json.load(open('brief.json'))
score=' '.join(open('score.txt').readlines()[1:]).split()
assert len(score)==len(brief)==247
meta=[];cats=[];vec=[]
for i,((name,cat,use,_),recipe) in enumerate(zip(brief,score),1):
 if cat not in cats:cats.append(cat)
 y,db,pk=render(i,recipe)
 slug=lambda s:re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
 path=Path(f'{len(cats):02}-{slug(cat)}/{i:03}-{slug(name)}.wav');path.parent.mkdir(exist_ok=True)
 raw=np.rint(y*8388608).astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes()
 with wave.open(str(path),'wb') as w:w.setparams((1,3,rate,0,'NONE','NONE'));w.writeframes(raw)
 vec.append(features(y));meta.append(dict(id=i,sound=name,category=cat,use=use,path=str(path),ms=len(y)//48,sha256=hashlib.sha256(raw).hexdigest(),level=round(db,2),peak=round(pk,3)))
assert len(set(m['sha256'] for m in meta))==247
V=np.array(vec);V/=np.linalg.norm(V,axis=1,keepdims=True)
s=np.triu(V@V.T,1)
print('pairs > .85',np.sum(s>.85),'peak',max(m['peak'] for m in meta),'db',min(m['level'] for m in meta),max(m['level'] for m in meta))
for k in s.ravel().argsort()[-18:][::-1]:
 i,j=divmod(k,247);print(i+1,j+1,meta[i]['sound'],meta[j]['sound'],round(s[i,j],3))
json.dump(meta,open('manifest.json','w'),indent=2)
