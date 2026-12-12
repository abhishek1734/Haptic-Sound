"""Run python synth.py with numpy and scipy installed. All times in milliseconds."""
import wave
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly
rate=48000
def save(name,x):
    assert abs(x).max()<.85
    with wave.open(name+'.wav','wb') as w:
        w.setparams((1,3,rate,0,'NONE','NONE'))
        w.writeframes(np.rint(x*8388607).astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
def band(x,lo,hi):
    return sosfilt(butter(2,[lo,hi],fs=rate,btype='bandpass',output='sos'),x)
demo=[]
# name, body Hz, decay, contact strength, noise cutoff, attack, rebound
for i,(name,f,d,k,h,a,r) in enumerate([
 ('Light',530,4.1,.47,4000,.25,.09),
 ('Balanced',425,5.8,.61,4600,.16,.16),
 ('Deep',305,7.4,.52,3700,.21,.16),
 ('Defined',440,4.9,.95,5750,.09,.29),
 ('Cushioned',365,7.9,.34,2700,.52,.08)],1):
    t=np.arange(round(48*(7*d+9)))/48
    noise=np.random.default_rng(704).standard_normal(len(t))
    grain=band(noise,950,h)
    def hit(delay,p):
        u=np.maximum(t-delay,0)
        def mode(freq,tau):
            phase=freq*p*(u+1.45*(1-np.exp(-u/1.65)))
            return np.sin(.002*np.pi*phase)*np.exp(-u/tau)
        body=mode(f,d)+.48*mode(f*1.83,d*.61)+.22*mode(f*3.19,d*.42)
        contact=(grain*2.7+.55*mode(2110,1.25))*np.exp(-u/1.55)
        return (body+k*contact)*(-np.expm1(-u/a))
    x=band(hit(0,1)+r*hit(6.3,1.19),85,9800)
    x[-96:]*=np.linspace(1,0,96)
    # Match energy with reduced weighting below 220 Hz
    x*=2.45/np.linalg.norm(band(x,220,12000))
    peak=abs(resample_poly(x,4,1)).max()
    print(name,round(len(x)/48,1),round(20*np.log10(peak),2))
    assert peak<.89
    save(f'Core-{i:02}-{name}',x)
    demo.extend([np.pad(x,(0,19200-len(x)))]*3+[np.zeros(19200)])
save('Core-Audition',np.concatenate([np.zeros(9600)]+demo))
