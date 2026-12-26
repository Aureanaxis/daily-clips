import json,subprocess,sys,os
sys.path.insert(0,'/home/claude/daily-clips/tools/glow'); import sfx
F='/home/claude/pl/ftool/f2.py'; M='/home/claude/daily-clips/tools/aa/music/'; S='/home/claude/pl/src/'
C=dict(w1='1cp9J7PuqBpvIpl1adms7WuWICQKLgWNN',w2='1hodDuSyx23Y7FZmuBR1bkpw7vZTeCTAB',w3='1zs85F3z3Meo1tZtL_-o2mIneIxhf2w5H',d='1D7TOnwaQjigkmS5JfvwMyXE9xAof8bhN',p='1PdonpLGVbyKDylWOEaOAU7oRTOe5x5_r',b='1bKR4lvFg3fN8MUcr_g1lvnj2kZjNiCxg')
def sc(c,s,d,k,*l): return dict(clip=S+C[c]+'.mp4',start=s,dur=d,kicker=k,lines=[[x.strip('*'),1 if x[0]=='*' else 0] for x in l])
def A(tt): return dict(brand=True,theme='light',scenes=[
 sc('w3',159.5,3.6,'POZNAJ ZAŁOŻYCIELA','ZANIM POZNAŁEM','WYKRESY, BYŁEM','*SPAWACZEM.'),
 sc('w1',1.2,3.2,'3 LATA NA SWOIM','NAJLEPSZA FIRMA','SPAWALNICZA W','*WEST YORKSHIRE.'),
 sc('d',4.95,2.8,'POTEM PRZYSZŁO ZŁOTO',*(('4 LATA BŁĘDÓW.','*BEZ MENTORA.') if tt else ('STRACIŁEM PONAD','*£65 000,','ZANIM TO POJĄŁEM.'))),
 sc('p',16.0,3.3,'DZIŚ','UCZĘ TRADINGU','*NA ŻYWO.')],
 end=dict(lines=[['ŻEBYŚ NIE MUSIAŁ',0],['UCZYĆ SIĘ SAM.',1]],pill='OBSERWUJ' if tt else 'SKOMENTUJ „GOLD”',dur=3.2),music=M+'opal_theme_c.m4a',music_start=8)
def B(tt): return dict(brand=True,theme='dark',scenes=[
 sc('b',BST,3.6,'POZNAJ ZAŁOŻYCIELA','Z POLSKI DO ANGLII.','*MIAŁEM 9 LAT.'),
 sc('w2',89.3,3.2,'ZOSTAŁEM SPAWACZEM','NOCNE ZMIANY','*PO 12 GODZIN.'),
 sc('w3',5,3.2,'PRZEZ 4 LATA','W WOLNE DNI','*NAUKA TRADINGU.'),
 sc('p',30,3.4,'A TERAZ','UCZĘ TEGO','*PO POLSKU.')],
 end=dict(lines=[['NAJPIERW EDUKACJA.',1],['AUREAN AXIS POLSKA.',0]],pill='OBSERWUJ' if tt else 'SKOMENTUJ „GOLD”',dur=3.2),music=M+'opal_theme_d.m4a',music_start=20)
BST=21
def mk(fn,name):
    for tt in (0,1):
        s=fn(tt); json.dump(s,open('spec.json','w'),ensure_ascii=False); o=f'out/{name}_{"TT" if tt else "FB"}.mp4'; t='tmp_f.mp4'
        subprocess.run(['python3',F,'spec.json',t],check=True)
        ds=[x['dur'] for x in s['scenes']]+[3.2]; T=sum(ds)-.35*(len(ds)-1); ev=[[0,'whoosh',.4],[.1,'bass',.6]]; a=0
        for d in ds[:-1]: a+=d-.35; ev+=[[a,'whoosh',.5],[a+.35,'pop',.5]]
        ev+=[[a+.1,'bass',.6],[a+.6,'chime',.35]]
        x=sfx.build(ev,T); sfx.write('f.wav',x/abs(x).max()*.8)
        subprocess.run(['ffmpeg','-v','error','-y','-i',t,'-i','f.wav','-filter_complex','[0:a]volume=.55[m];[m][1:a]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',o],check=True)
        if not tt: subprocess.run(['ffmpeg','-v','error','-y','-i',t,'-i','f.wav','-map','0:v','-map','1:a','-af','loudnorm=I=-16:TP=-1.5','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',o.replace('_FB','_IG')],check=True)
if __name__=='__main__': mk(B,'11_zalozyciel_z_polski')
