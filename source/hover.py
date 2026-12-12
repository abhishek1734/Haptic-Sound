import wave, numpy as np
from scipy.signal import resample_poly
def write(name,x):
 assert max(abs(x))<.9
 with wave.open(name+'.wav','wb') as w:
  w.setparams((1,3,48000,0,'NONE','NONE'))
  w.writeframes(np.rint(x*8388608).astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
demo=np.zeros(9*48000)
for i,(name,source) in enumerate(zip(['Soft','Balanced','Deep'],['Core-05-Cushioned','Core-01-Blend','Core-03-Deep'])):
 with wave.open(source+'.wav') as w:
  x=np.frombuffer(w.readframes(w.getnframes()),'u1').reshape(-1,3)@np.array([1,256,65536])
  x=((x+8388608)%16777216-8388608)/8388608
 y=resample_poly(x,8,9)[:1440]
 t=np.arange(len(y))/48
 y*=np.exp(-t/8)*(1-np.exp(-t/.25))*np.minimum(1,(30-t)/4)
 y*=.36*np.linalg.norm(x)/np.linalg.norm(y)
 write('Hover-'+name,y)
 for ms,z in [(200,y),(650,x),(1500,y),(1750,y),(2000,y)]:
  j=144000*i+48*ms
  demo[j:j+len(z)]=z
write('Hover-Comparison',demo)
