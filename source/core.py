"""Core 100. Run with Python 3, NumPy and SciPy. No samples required."""
import numpy as np
from scipy.signal import sosfilt,butter,resample_poly
import io,wave,json,zipfile,hashlib
from pathlib import Path
# name, character, intensity (1..3), length in ms, resonances in Hz separated by spaces, pitch sweep in semitones
score="""Buttons
Press|Wood|2|47|292|-3
Click|Snap|2|42|472 329|-2
Release|Tick|1|29|692|2
Hover|Air|1|31|810|4
Double click|Snap|2|139|510 366 510 366|0
Long press|Pulse|2|164|318 477|4
Cancel press|Wood|1|56|390 245|-3
Repeat|Tick|1|30|868 580|0
Primary action|Pop|3|69|369 554|3
Disabled|Pulse|1|81|218 196|-1
Switches
Toggle on|Snap|2|62|318 604|2
Toggle off|Snap|2|64|604 318|-2
Check|Tick|2|43|616 932|1
Uncheck|Tick|1|42|847 466|-1
Radio select|Pop|2|49|498|5
Select all|Chime|2|137|494 622 740|0
Clear selection|Air|1|84|668|-9
Lock|Wood|3|98|462 255 201|-2
Unlock|Snap|2|86|251 482 650|2
Mode switch|Pulse|2|83|349 466|0
Navigation
Forward|Air|2|112|364|9
Back|Air|2|112|545|-9
Tab switch|Tick|1|37|508 670|1
Home|Chime|2|151|523 392|0
Next page|Wood|2|62|369 466|2
Previous page|Wood|2|62|466 369|-2
Jump to top|Pop|2|104|329 658|5
Anchor reached|Pulse|1|60|392|-1
Enter section|Chime|2|131|440 554|0
Exit section|Chime|1|125|554 440|0
Panels
Menu open|Pop|2|77|315 476|3
Menu close|Pop|2|72|476 315|-3
Expand|Wood|2|78|314 388 493|1
Collapse|Wood|1|76|493 388 314|-1
Modal open|Pulse|2|149|294 440|5
Modal close|Pulse|2|130|440 294|-5
Sheet up|Air|2|144|292|11
Sheet down|Air|2|144|552|-11
Tooltip|Tick|1|26|1080|1
Dismiss|Snap|1|46|570 315|-5
Sliders
Step|Tick|1|19|718|0
Fine step|Tick|1|14|1065|0
Coarse step|Wood|2|34|408|0
Snap to value|Snap|2|42|558 412|0
Minimum|Pulse|2|63|246|-4
Maximum|Pulse|2|63|661|4
Centre detent|Wood|2|37|339 452|0
Scrub|Air|1|27|495|2
Dial turn|Tick|1|52|512 545 577|0
Limit reached|Snap|3|93|354 354|-2
Gestures
Swipe left|Air|2|121|634|-8
Swipe right|Air|2|121|399|8
Drag start|Wood|2|51|282 422|3
Drag over|Tick|1|24|631|-2
Drop|Wood|3|83|336 214 184|-4
Pull to refresh|Pulse|2|172|235|12
Flick|Air|1|64|718|-12
Pinch in|Pop|2|96|584 369|-6
Pinch out|Pop|2|96|369 584|6
Bounce back|Pop|2|127|293 448 326|4
Editing
Key tap|Wood|1|29|398|-1
Spacebar|Wood|2|45|268 189|-1
Backspace|Tick|1|36|594 412|-3
Enter|Snap|2|62|388 262|0
Copy|Snap|2|84|592 592|0
Paste|Pop|2|67|413 309|-2
Cut|Air|2|51|952|-6
Undo|Pulse|2|88|554 370|-3
Redo|Pulse|2|88|370 554|3
Save|Chime|2|155|494 740|0
Feedback
Success|Chime|3|250|523 659 784|0
Error|Pulse|3|195|277 220|-2
Warning|Pulse|3|186|466 440|0
Information|Chime|2|148|622|0
Confirm|Pop|2|98|440 659|2
Cancel|Wood|2|72|407 264|-2
Validation passed|Tick|1|61|672 896|1
Invalid input|Snap|2|91|347 294|-2
Loading step|Pulse|1|48|392|2
Complete|Chime|3|291|392 523 784 1047|0
Notifications
Message received|Pop|2|135|523 698|3
Message sent|Air|2|106|483|12
Reminder|Chime|2|244|659 587 659|0
Alert|Pulse|3|215|740 740|0
Mention|Chime|2|198|587 880|0
Inbox update|Pop|1|93|492 584|2
Incoming call|Chime|3|376|494 622 494 622|0
Call connected|Pulse|2|143|392 494|1
Call ended|Pulse|2|143|494 392|-1
Mute|Wood|1|39|306|-5
Social
Like|Pop|2|87|493 740|4
Unlike|Pop|1|79|740 493|-4
Bookmark|Snap|2|68|486 651|1
Remove bookmark|Snap|1|61|651 486|-1
Follow|Chime|2|173|440 659|0
Unfollow|Wood|1|58|440 293|-3
Share|Air|2|118|521|7
Reaction|Pop|2|154|392 587 784|5
New comment|Tick|2|79|610 815|2
Achievement|Chime|3|345|523 659 784 1047|0"""
root=Path(__file__).resolve().parent.parent
bank=[];files={};groups=[]
def band(x,lo,hi):
 return sosfilt(butter(2,[lo,hi],btype='bandpass',fs=48000,output='sos'),x)
def render(kind,level,ms,notes,slide):
 t=np.arange(ms*48)/48
 rng=np.random.default_rng(488+len(bank))
 y=np.zeros_like(t);n=len(notes)
 ends=dict(Snap=.31,Tick=.39,Wood=.35,Chime=.54,Pulse=.51,Pop=.43,Air=.32)
 times=np.linspace(0,ms*ends[kind],n)
 if len(bank)==4:times=[0,11,79,90]
 if len(bank)==49:times=[0,47]
 for j,(start,f) in enumerate(zip(times,notes)):
  u=np.maximum(t-start,0)
  length=min(ms-start,ms-times[-1]+ms*.07)
  if len(bank)==4:length=38
  q=u/length
  noise=rng.normal(size=len(t))
  def osc(r=1,bend=0,fall=2):
   hz=f*r*2**((bend*np.exp(-u/fall)+slide*(1-np.exp(-q*6)))/12)
   return np.sin(np.cumsum(hz*(u>0))*np.pi/24000)
  def env(attack,decay):
   return -np.expm1(-u/attack)*np.exp(-q*decay)
  if kind=='Wood':
   a=(osc(1,3)+.57*osc(1.62,2)*np.exp(-q*4)+.32*osc(2.71))*env(.23,6)+band(noise,500,2600)*env(.1,19)
  elif kind=='Snap':
   a=band(noise,950,5300)*env(.07,26)*2.7+(osc(1,9)+.52*osc(2.17,6))*env(.16,8)
  elif kind=='Tick':
   a=(osc(1,4,.7)+.54*osc(2.36)+.3*osc(3.11))*env(.09,8)+band(noise,1600,6800)*env(.06,15)
  elif kind=='Pop':
   a=(osc(1,13,length*.095)+.25*osc(2,15,length*.07))*env(.55,6)
  elif kind=='Air':
   a=(band(noise,420,3200)*2.4+.25*osc(1)) * env(length*.19,4)
   a=band(a,200,3700)
   a[:int(start*48)]=0
  elif kind=='Pulse':
   a=np.tanh(1.45*osc(1,1.5,4)+.19*osc(2))*env(1.45,5)
  else:
   a=(osc()+.26*osc(2.003)*np.exp(-q*3)+.13*osc(3.014)*np.exp(-q*5))*env(1.8,4)
  y+=a*(.76+.24*(j+1)/n)
 y=band(y,90,10700)
 y[-min(480,len(y)//5):]*=np.linspace(1,0,min(480,len(y)//5))**2
 y[:4]*=np.linspace(0,1,4)
 target=[0,1.18,2.45,3.86][level]*(ms/60)**.18
 y*=min(target/np.linalg.norm(band(y,235,10500)),.59/max(abs(y)))
 assert np.max(np.abs(resample_poly(y,4,1)))<.85 and np.linalg.norm(y)>.5
 return np.rint(y*8388608).astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes()
for row in score.splitlines():
 if '|' not in row:
  groups.append(row);continue
 name,kind,level,ms,pitches,slide=row.split('|')
 code=f'{len(bank)+1:03}'
 path=f'{len(groups):02}-{groups[-1].lower()}/{code}-{name.lower().replace(" ","-")}.wav'
 raw=render(kind,int(level),int(ms),list(map(int,pitches.split())),int(slide))
 out=io.BytesIO()
 with wave.open(out,'wb') as w:
  w.setparams((1,3,48000,0,'NONE','NONE'));w.writeframes(raw)
 files[path]=out.getvalue()
 bank.append(dict(code=code,name=name,category=groups[-1],character=kind,intensity=['','Light','Medium','Strong'][int(level)],ms=int(ms),path=path))
assert len(set(files.values()))==len(bank)==100
assert all(sum(m['category']==c for m in bank)==10 for c in groups)
with zipfile.ZipFile(root/'Haptic-Core.zip','w') as z:
 for path,content in files.items():z.writestr(zipfile.ZipInfo(path),content)
 z.writestr(zipfile.ZipInfo('manifest.json'),json.dumps(bank,indent=2))
print(len(bank),sum(m['ms'] for m in bank),sum(map(len,files.values())))
