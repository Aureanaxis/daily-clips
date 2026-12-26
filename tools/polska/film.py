import sys,time,os,cv2,numpy as np
from playwright.sync_api import sync_playwright
INIT="localStorage.setItem('tour-done-v1:demo','1');localStorage.setItem('aa-prefs',JSON.stringify({lang:'pl',scheme:'dark'}))"
HIDE="""()=>{document.querySelectorAll('div,span').forEach(x=>{if(x.childElementCount==0&&x.textContent=='Widok VIP'){let p=x;while(p&&!p.textContent.includes('Widok darmowy'))p=p.parentElement;if(p)p.style.opacity=0;}
 if(x.childElementCount==0&&x.textContent.startsWith('Nowy sygnał · ')){let p=x;for(let i=0;i<12&&p;i++){if(p.textContent.includes('Zobacz')){p.style.opacity=0;break}p=p.parentElement}}})}"""
# find the visible scroller
SC="""y=>{const c=[...document.querySelectorAll('div')].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return e.scrollHeight>e.clientHeight+60&&/(auto|scroll)/.test(s.overflowY)&&r.width>380&&r.height>500&&r.x>-5&&r.x<20&&s.visibility!='hidden'&&e.offsetParent});const e=c[c.length-1];if(e)e.scrollTop=y;return c.length}"""
def film(name,tab,vip,secs,y0,y1,warm=8000,test=False):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'])
        c=b.new_context(viewport={'width':414,'height':860},device_scale_factor=2,locale='pl-PL',timezone_id='Europe/Warsaw',is_mobile=True,has_touch=True)
        c.add_init_script(INIT); pg=c.new_page(); pg.clock.install(); pg.goto('http://127.0.0.1:8098/learn'); pg.wait_for_timeout(5000)
        if vip: pg.get_by_text('Widok VIP',exact=True).last.click(force=True); pg.wait_for_timeout(2500)
        pg.get_by_text(tab,exact=True).last.click(force=True); pg.wait_for_timeout(warm)
        n=pg.evaluate(SC,y0); pg.wait_for_timeout(400); pg.evaluate(HIDE)
        d=f'cap2/{name}'; os.makedirs(d,exist_ok=True)
        pg.clock.pause_at(pg.evaluate('Date.now()')+300)
        N=2 if test else int(secs*30); t=time.time()
        for i in range(N):
            k=max(0,min(1,(i/30-.7)/max(.1,secs-1.4))); k=k*k*(3-2*k)
            if y1!=y0: pg.evaluate(SC,y0+(y1-y0)*k)
            pg.clock.run_for(33); pg.evaluate(HIDE)
            pg.evaluate("i=>document.getAnimations().forEach(a=>{if(a.__b===undefined){a.pause();a.__b=(a.currentTime||0)-i*33.333}a.currentTime=Math.max(0,a.__b+i*33.333)})",i)
            for r in range(5):
                raw=pg.screenshot(type='jpeg',quality=93); im=cv2.imdecode(np.frombuffer(raw,np.uint8),0); v=[float(im[1590:1690,40+120*q:160+120*q].std()) for q in range(6)]
                if i==0 and r==0: ref=v
                if i==0:
                    ref=[max(a,b) for a,b in zip(ref,v)]
                    if r<3: continue
                if all(b>a*.7 for a,b in zip(ref,v)): break
            open(f'{d}/{i:04d}.jpg','wb').write(raw)
        print(name,pg.url,'scrollers',n,'s/frame',round((time.time()-t)/N,2),flush=True); b.close()
S={'coach':('Coach',1,4.6,0,0),'learn':('Nauka',1,3.0,0,330),'rules':('Dyscyplina',1,2.8,0,60),'lock':('Dyscyplina',1,2.6,330,480),'check':('Aurean Trades',1,2.8,560,900),'rank':('Rangi',0,3.0,0,0)}
if __name__=='__main__':
    t='-t' in sys.argv
    for n in [a for a in sys.argv[1:] if a!='-t'] or S: film(n,*S[n],test=t)
