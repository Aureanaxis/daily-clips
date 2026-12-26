import sys; from pl import *
PROMO['join']['scenes'][1]['cap']='Sam nie widzisz <b>swoich błędów</b>.'
M=[f'{G}/../aa/music/opal_theme{x}.m4a' for x in ('','_b','_c','_d')]
def lesson(n):
    k=ORDER.index(n)+1; h,ts,d=build(n); E=d['end']; dur=E+3.8; fr=tempfile.mkdtemp()
    make.HERE=G; make.render_frames(h,fr,dur)
    ev=[[0,'whoosh',.3],[.1,'bass',.5]]
    for t in ts: ev+=[[t,'whoosh',.35],[t+.08,'pop',.5]]
    ev+=[[E,'whoosh',.5],[E+.1,'bass',.6],[E+.6,'pop',.8],[E+.65,'chime',.3]]
    m=M[k%4]; o=f'/home/claude/pl/out/{k:02d}_{n}'
    make.encode(fr,dur,ev,m,k*3,o+'_FB.mp4'); os.replace(o+'_FB_ig.mp4',o+'_IG.mp4')
    # TikTok: only the end card differs
    from playwright.sync_api import sync_playwright
    h2,_,_=build(n,True); f=f'{G}/_tt_{os.getpid()}.html'; open(f,'w').write(h2)
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto('file://'+f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
        for i in range(int(E*30)-1,int(round(dur*30))): pg.evaluate('t=>render(t)',i/30); pg.screenshot(path=f'{fr}/{i:05d}.jpg',type='jpeg',quality=92)
        b.close()
    os.remove(f); make.encode(fr,dur,ev,m,k*3,o+'_TT.mp4'); os.remove(o+'_TT_ig.mp4'); print('done',n,flush=True)
def promo(n,k):
    sp=PROMO[n]; h=open(f'{G}/glow_promo.html').read().replace('__SPEC__',json.dumps(sp)); ev,dur=make.promo_events(sp); fr=tempfile.mkdtemp()
    make.render_frames(h,fr,dur); o=f'/home/claude/pl/out/{k:02d}_{n}'
    make.encode(fr,dur,ev,M[k%4],5,o+'_FB.mp4'); os.replace(o+'_FB_ig.mp4',o+'_IG.mp4'); print('done',n,flush=True)
for a in sys.argv[1:]:
    promo(a,{'app':8,'join':9}[a]) if a in PROMO else lesson(a)
