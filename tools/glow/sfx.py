import numpy as np, subprocess, sys, json, wave
SR=48000
rng=np.random.default_rng(7)
def env(n,a=0.002,d=0.05):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def lp(x,k=0.15):
    y=np.zeros_like(x);acc=0
    for i,v in enumerate(x): acc+=k*(v-acc); y[i]=acc
    return y
def click(g=1.0):
    n=int(.04*SR);t=np.arange(n)/SR
    return g*(0.6*np.sin(2*np.pi*2600*t)*env(n,0.0005,0.008)+0.5*rng.standard_normal(n)*env(n,0.0003,0.003))
def tick(g=0.35):
    n=int(.03*SR);t=np.arange(n)/SR;f=rng.uniform(3200,4200)
    return g*(np.sin(2*np.pi*f*t)*env(n,0.0003,0.004)+0.4*rng.standard_normal(n)*env(n,0.0002,0.002))
def pop(g=0.8):
    n=int(.12*SR);t=np.arange(n)/SR;f=700*np.exp(-t*18)+220
    return g*np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.045)
def whoosh(g=0.5,dur=0.45):
    n=int(dur*SR);x=rng.standard_normal(n);t=np.linspace(0,1,n)
    e=np.sin(np.pi*t)**2
    # sweep a simple one-pole lowpass cutoff up
    y=np.zeros(n);acc=0
    k=0.02+0.25*t
    for i in range(n): acc+=k[i]*(x[i]-acc); y[i]=acc
    return g*1.8*y*e
def thud(g=0.9):
    n=int(.25*SR);t=np.arange(n)/SR
    return g*(np.sin(2*np.pi*(95*np.exp(-t*6))*t*1.0+0)*env(n,0.001,0.08)+0.25*lp(rng.standard_normal(n),0.08)*env(n,0.0005,0.03))
def bass(g=1.0):
    n=int(1.4*SR);t=np.arange(n)/SR;f=60*np.exp(-t*0.8)+38
    return g*(np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.004,0.45)+0.3*lp(rng.standard_normal(n),0.05)*env(n,0.001,0.06))
def chime(g=0.35):
    n=int(1.2*SR);t=np.arange(n)/SR
    return g*(np.sin(2*np.pi*1046*t)+0.6*np.sin(2*np.pi*1568*t)+0.3*np.sin(2*np.pi*2093*t))*env(n,0.003,0.35)
FX=dict(click=click,tick=tick,pop=pop,whoosh=whoosh,thud=thud,bass=bass,chime=chime)
def build(events,dur):
    out=np.zeros(int(dur*SR)+SR)
    for t,name,*g in events:
        s=FX[name](*g) if g else FX[name]()
        i=int(t*SR); out[i:i+len(s)]+=s[:len(out)-i]
    return out[:int(dur*SR)]
def write(path,x):
    x=np.clip(x,-1,1);st=np.stack([x,x],1)
    with wave.open(path,'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype('<i2').tobytes())
if __name__=='__main__':
    ev=json.load(open(sys.argv[1]));dur=float(sys.argv[2])
    x=build(ev,dur);x=x/max(1e-9,np.abs(x).max())*0.8;write(sys.argv[3],x)
