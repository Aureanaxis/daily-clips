import sys,os,json,tempfile
from pl import *
SC=[('coach',0,54,'Co jest <b>w środku</b> aplikacji?'),('coach',54,138,'Pytaj <b>Zeusa</b>. Po polsku.'),('learn',0,90,'Kurs <b>krok po kroku</b>.'),('rules',0,84,'Twoje zasady. <b>Pod kontrolą.</b>'),('lock',0,78,'Zły dzień? <b>Zablokuj się.</b>'),('rank',0,90,'Uczysz się? <b>Awansujesz.</b>')]
def page(tt):
    l1,l2=('Tak to wygląda','OD ŚRODKA') if tt else ('Skomentuj','„GOLD”')
    j=[]; t=0
    for n,a,b,c in SC: j.append(dict(n=n,a=a,s=t,e=t+(b-a)/30,cap=c)); t+=(b-a)/30
    return t,'''<!doctype html><meta charset=utf-8><link rel=stylesheet href=base.css><style>body{background:#030303;color:#F0EEE8;perspective:2200px}
.cap{position:absolute;left:0;right:0;top:215px;text-align:center;font-weight:500;font-size:62px;letter-spacing:-.5px}.cap b{font-weight:700;color:#F1CF7A}
#floor{position:absolute;left:-200px;right:-200px;top:1150px;height:900px;background:radial-gradient(ellipse at 50% 40%,rgba(214,170,80,.38),transparent 60%)}
#ph{position:absolute;left:216px;top:365px;width:648px;height:1346px;border-radius:78px;padding:12px;background:linear-gradient(145deg,#F6E2A8,#8a6a2c 35%,#2a2010 55%,#D6B260);box-shadow:0 0 70px rgba(241,207,122,.45),0 0 160px rgba(214,170,80,.25)}
#scr{width:624px;height:1322px;border-radius:66px;overflow:hidden;background:#000;position:relative}#scr img{position:absolute;left:0;width:624px;top:13px}
#sh{position:absolute;inset:0;border-radius:66px}
#dust{position:absolute;inset:0}#logo{position:absolute;width:320px;left:380px;top:540px}
.endbox{position:absolute;left:50%;top:1010px;min-width:360px;padding:44px 60px;white-space:nowrap;border-radius:32px;border:2px solid rgba(241,207,122,.8);box-shadow:0 0 50px rgba(241,207,122,.45),inset 0 0 40px rgba(241,207,122,.25);background:rgba(20,15,6,.8);text-align:center}
.l1{font-size:38px}.l2{font-size:54px;font-weight:800;color:#F1CF7A;margin-top:10px}
#risk,#note{position:absolute;left:130px;right:130px;text-align:center;font-size:25px;line-height:1.45;color:#8d8577}#risk{top:1480px}#note{top:1738px}
</style><div id=floor></div><canvas id=dust width=1080 height=1920></canvas><div id=ph><div id=scr><img id=im><div id=sh></div></div></div><div id=cap class=cap></div><div id=note>Prawdziwe ekrany aplikacji. Dane przykładowe.</div>
<img id=logo src=logo_gold.png><div id=box class=endbox><div class=l1>'''+l1+'''</div><div class=l2>'''+l2+'''</div></div><div id=risk>Aplikacja edukacyjna. Trading wiąże się z wysokim ryzykiem. Ryzykuj tylko tyle, ile możesz stracić. To nie jest porada inwestycyjna.</div>
<script src=common.js></script><script>const S='''+json.dumps(j,ensure_ascii=False)+''',E='''+str(t)+''';
const rnd=(()=>{let s=11;return()=>{s=(s*16807)%2147483647;return s/2147483647}})();const P=[...Array(80)].map(()=>[rnd()*1080,rnd()*1920,.6+rnd()*2.4,rnd()*6.28,.2+rnd()*.6]);
window.render=async function(t){const c=$('dust').getContext('2d');c.clearRect(0,0,1080,1920);P.forEach(p=>{let y=(p[1]-t*30*p[4])%1920;if(y<0)y+=1920;c.fillStyle=`rgba(241,207,122,${.25+.25*Math.sin(t*2+p[3])})`;c.beginPath();c.arc(p[0]+Math.sin(t*.5+p[3])*12,y,p[2],0,7);c.fill()});
 const e=t>=E,i=S.findIndex(s=>t>=s.s-1e-6&&t<s.e-1e-6),s=S[i<0?S.length-1:i];
 if(!e){const f=s.a+Math.round((t-s.s)*30),src=`file:///home/claude/pl/cap2/${s.n}/${String(f).padStart(4,'0')}.jpg`;const im=$('im');im.src=src;await im.decode();
  $('cap').innerHTML=s.cap;const k=eo(prog(t,s.s,.35)),o=prog(t,s.e-.15,.15);$('cap').style.opacity=(i==0?1:k)*(1-o);$('cap').style.transform=`translateY(${i==0?0:(1-k)*22}px)`;}
 else $('cap').style.opacity=0;
 const cut=i>1&&!e?1-eo(prog(t,s.s,.55)):0,dir=i%2?1:-1,out=e?eio(prog(t,E,.45)):0,inn=eo(prog(t,0,.7));
 $('ph').style.transform=`translateY(${Math.sin(t*1.4)*6+out*500+(1-inn)*120}px) rotateY(${dir*cut*38+Math.sin(t*.9)*5}deg) rotateX(${Math.cos(t*.8)*2.5+out*30}deg) scale(${(1-cut*.07)*(1+.03*Math.sin(t*.6))*(1-out*.3)})`;$('ph').style.opacity=1-out;
 const g=((t*.45)%1.6)-.3;$('sh').style.background=`linear-gradient(115deg,transparent ${g*100-12}%,rgba(255,240,200,.13) ${g*100}%,transparent ${g*100+12}%)`;
 $('note').style.opacity=e?0:.9;const ke=eo(prog(t,E+.25,.5));$('logo').style.opacity=e?ke:0;$('logo').style.transform=`translateY(${(1-ke)*30}px)`;
 const kb=back(prog(t,E+.6,.55));$('box').style.opacity=e?prog(t,E+.6,.25):0;$('box').style.transform=`translateX(-50%) scale(${.6+.4*kb})`;$('risk').style.opacity=e?prog(t,E+1,.4):0;$('floor').style.opacity=.75+.25*Math.sin(t*1.3)}</script>'''
def shoot(pg,f,ts,pat):
    pg.goto('file://'+f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    for i,t in ts: pg.evaluate('t=>render(t)',t); pg.screenshot(path=pat%i,type='jpeg',quality=93)
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    test='-t' in sys.argv; fr=tempfile.mkdtemp(); f=f'{G}/_app_pl.html'
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={'width':1080,'height':1920})
        E,h=page(0); open(f,'w').write(h); dur=E+3.4
        if test:
            shoot(pg,f,list(enumerate([.5,2.6,E-13.5+.0 if 0 else SC and 5.2,8.6,11.4,14.2,E+2.5])),fr+'/%02d.jpg'); os.system(f'ffmpeg -v error -y -i {fr}/%02d.jpg -vf scale=420:-1,tile=7x1 -frames:v 1 chk3/app.png')
        else:
            N=int(dur*30); shoot(pg,f,[(i,i/30) for i in range(N)],fr+'/%05d.jpg')
            ev=[[0,'whoosh',.5],[.1,'bass',.6]]; t=0
            for n,a,z,c in SC: ev+=[[t,'whoosh',.45],[t+.1,'pop',.55]]; t+=(z-a)/30
            ev+=[[3.0,'chime',.25],[10.6,'click'],[14.6,'chime',.3],[E,'whoosh',.6],[E+.1,'bass',.6],[E+.6,'pop',.8],[E+.65,'chime',.3]]
            m=f'{G}/../aa/music/opal_theme_b.m4a'; o='/home/claude/pl/out/08_app'
            make.encode(fr,dur,ev,m,6,o+'_FB.mp4'); os.replace(o+'_FB_ig.mp4',o+'_IG.mp4')
            _,h=page(1); open(f,'w').write(h); shoot(pg,f,[(i,i/30) for i in range(int(E*30)-1,N)],fr+'/%05d.jpg')
            make.encode(fr,dur,ev,m,6,o+'_TT.mp4'); os.remove(o+'_TT_ig.mp4'); print('app',dur)
        b.close(); os.remove(f)
