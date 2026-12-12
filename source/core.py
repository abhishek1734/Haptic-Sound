from pathlib import Path
import wave,json,zipfile,io
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly
root=Path('Core'); root.mkdir(exist_ok=True)
meta=[]
def put(name,data):
 path=group.lower()+'/'+name.lower().replace(' ','-')+'.wav'
 p=root/path;p.parent.mkdir(exist_ok=True);p.write_bytes(data)
 with wave.open(str(p)) as w:
  assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(48000,1,3)
  a=np.frombuffer(w.readframes(w.getnframes()),'u1').reshape(-1,3)@[1,256,65536]
  x=((a+8388608)%16777216-8388608)/8388608
  assert .01<max(abs(resample_poly(x,4,1)))<.89
 meta.append(dict(category=group,name=name,path=path,ms=round(len(x)/48)))
group='Buttons'
for name,src in zip(['Click Soft','Click Balanced','Click Deep','Hover'],['Core-05-Cushioned','Core-01-Blend','Core-03-Deep','Hover-Balanced']):
 put(name,Path(src+'.wav').read_bytes())
# base Hz, decay ms, pitch drift in semitones, second strike Hz, delay ms, texture, energy
def cue(name,f,d,shift=0,f2=0,gap=0,k=.35,energy=2):
 rng=np.random.default_rng(88+len(meta))
 t=np.arange(round(48*(gap+6*d+3)))/48
 def strike(delay,hz,drift):
  u=np.maximum(t-delay,0)
  tone=d>=19
  freq=hz*2**((drift*(1-np.exp(-u/(d*.8)))+(0.28 if tone else 6)*np.exp(-u/1.4))/12)
  ph=np.cumsum(freq*(u>0))*np.pi/24000
  air=sosfilt(butter(2,[640,2600+min(hz,900)],fs=48000,btype='bandpass',output='sos'),rng.normal(size=len(t)))
  body=np.sin(ph)+.39*np.sin(ph*(2 if tone else 1.81))*np.exp(-u/d)+.17*np.sin(ph*3.14)*np.exp(-3*u/d)
  return (1-np.exp(-u/(1.8 if tone else .28)))*(body*np.exp(-u/d)+k*air*3*np.exp(-u/(d*.55 if abs(drift)>4 else 1.6)))
 x=strike(0,f,shift)
 if f2:x=x*.84+strike(gap,f2,shift*.32)
 x=sosfilt(butter(2,95,fs=48000,btype='high',output='sos'),x)
 x[-120:]*=np.linspace(1,0,120)
 x*=min(energy/np.linalg.norm(x),.44/max(abs(x)))
 out=io.BytesIO()
 with wave.open(out,'wb') as w:
  w.setparams((1,3,48000,0,'NONE','NONE'))
  w.writeframes(np.rint(x*8388608).astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
 put(name,out.getvalue())
cue('Press',284,7,-3,k=.51);cue('Release',505,4,2,k=.32,energy=1.55)
group='Toggles'
cue('On',312,5,1,574,24,.66);cue('Off',496,6,-2,284,21,.61)
group='Selection'
cue('Select',466,10,3);cue('Deselect',430,9,-5,k=.23,energy=1.65);cue('Checkbox',412,4,1,654,13,.74);cue('Radio',595,7,-4,k=.16)
group='Navigation'
cue('Forward',334,16,7,k=.46);cue('Back',492,16,-7,k=.46);cue('Tab Switch',401,5,0,510,10,.48,1.6)
group='Menus'
cue('Open',292,18,9);cue('Close',442,15,-9);cue('Expand',360,8,2,475,32);cue('Collapse',475,8,-2,360,29)
group='Cards'
cue('Hover',325,4,3,k=.53,energy=.8);cue('Lift',251,14,6,k=.72);cue('Drop',272,9,-2,219,17,.59)
group='Sliders'
cue('Tick',615,2.6,k=.72,energy=.78);cue('Snap',478,4,-2,k=.85,energy=1.55);cue('Limit',275,5,-1,275,28,.46,1.48)
group='Status'
cue('Success',523,44,0,784,86,.09,3.6);cue('Error',311,26,-2,247,101,.27,3);cue('Warning',440,31,0,415,111,.14,3);cue('Info',659,39,0,k=.08,energy=2.8)
group='Notifications'
cue('Message',587,31,1,740,54,.11,3.2);cue('Notification',659,58,0,988,105,.07,3.9);cue('Alert',784,29,0,784,117,.17,3.4)
group='Modals'
cue('Open',247,21,7,392,53,.25);cue('Close',392,20,-7,247,49,.25);cue('Confirm',440,23,0,659,57,.22,2.6);cue('Dismiss',426,13,-10,k=.77)
group='Gestures'
cue('Swipe',410,25,-9,k=4,energy=1.65);cue('Drag',270,18,6,k=3,energy=1.32);cue('Drop',308,10,-4,235,26,.75);cue('Pull',208,24,11,k=1.4)
group='Special'
cue('Like',392,17,7,659,42,.18,2.5);cue('Unlike',574,13,-6,353,36,.19);cue('Bookmark',380,6,1,573,35,.5);cue('Copy',520,5,0,520,47,.54)
assert len(set((root/m['path']).read_bytes() for m in meta))==44
with zipfile.ZipFile('Haptic-Core.zip','w') as z:
 for m in meta:z.write(root/m['path'],m['path'])
 z.writestr('manifest.json',json.dumps(meta,indent=2))
print(len(meta),sum(m['ms'] for m in meta))
