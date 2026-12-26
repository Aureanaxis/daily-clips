import re,sys,os,json,tempfile,shutil,subprocess
G='/home/claude/daily-clips/tools/glow'; sys.path.insert(0,G); import make
RISK='Handel na rynku forex i CFD wiąże się z wysokim ryzykiem. Ryzykuj tylko tyle, ile możesz stracić. Materiał edukacyjny. To nie jest porada inwestycyjna.'
ERISK='Trading forex and CFDs is high risk. Only risk what you can afford to lose. Educational content only. Not financial advice.'
STOP='Najpierw ustal <b>stop loss</b>.'
L={
'consolidation':dict(light=0,end=24.2,rep=[('What is<br>','Co to jest<br>'),('consolidation?','konsolidacja?'),('Why gold goes quiet before it moves.','Dlaczego złoto cichnie przed ruchem.'),("'CONSOLIDATION'","'KONSOLIDACJA'"),("'YOUR ZONE'","'STREFA'"),('WAIT FOR THE CLOSE.','CZEKAJ NA ZAMKNIĘCIE.'),('Breakouts can fake out. The close is your clue.','Wybicie bywa fałszywe. Zamknięcie to wskazówka.')],
 caps=['Cena jest w <b>trendzie</b>.','Potem robi się <b>spokojnie</b>.','Świece są coraz <b>mniejsze</b>.','To jest <b>konsolidacja</b>.','Napięcie <b>rośnie</b>.','Nie zgaduj <b>kierunku</b>.','Czekaj na <b>zamknięcie poza nią</b>.','Potem obserwuj <b>retest</b>.','Krawędź to <b>twoja strefa</b>.',STOP,'Najpierw cisza. <b>Potem ruch.</b>']),
'risk_reward':dict(light=1,end=14.2,rep=[('What is<br>','Co to jest<br>'),('risk-to-reward?','ryzyko do zysku?'),('Plan your stop before your target.','Najpierw stop, potem cel.'),('>TARGET<','>CEL<'),('>ENTRY<','>WEJŚCIE<'),('>PLAN FIRST<','>NAJPIERW PLAN<')],
 caps=['Cena <b>cofa się</b>.','Tu planujesz <b>wejście</b>.','Stop <b>pod dołkiem</b>.','Cel <b>dwa razy dalej</b>.','Ryzykujesz <b>1</b>, celujesz w <b>2</b>.','Potem <b>trzymaj się planu</b>.','To plan. <b>Nie obietnica.</b>']),
'multi_timeframe':dict(light=1,end=24.2,rep=[('Why use<br>','Po co ci<br>'),('two timeframes?','dwa interwały?'),('Big chart for direction. Small for timing.','Duży wykres: kierunek. Mały: moment.'),("'ZONE'","'STREFA'"),("'4-HOUR ZONE'","'STREFA 4H'"),('4-HOUR','4H'),("'TIMING'","'MOMENT'"),('TOP DOWN.','OD OGÓŁU DO SZCZEGÓŁU.'),('The bigger trend can still change.','Większy trend też może się zmienić.')],
 caps=['Zacznij od wykresu <b>4H</b>.','W którą stronę <b>idzie cena</b>?','Wyższe szczyty = <b>trend w górę</b>.','Zaznacz <b>strefę</b> cofnięcia.','Teraz przejdź na <b>15 minut</b>.','Cena wchodzi w <b>twoją strefę</b>.','Czekaj na <b>zamknięcie w górę</b>.','4H = <b>kierunek</b>.','15 minut = <b>moment wejścia</b>.',STOP,'Najpierw <b>szerszy obraz</b>.']),
'london_open':dict(light=0,end=24.2,rep=[('What happens at<br>','Co się dzieje, gdy<br>'),('the London open?','otwiera się Londyn?'),('Why gold wakes up at 8am UK.','Dlaczego złoto budzi się o 9:00.'),("'ASIA'","'AZJA'"),("'08:00 UK'","'9:00 PL'"),("'LONDON OPEN'","'LONDYN'"),("'YOUR ZONE'","'STREFA'"),("'FIRST MOVE'","'ZMYŁKA'"),('PLAN FIRST. THEN TRADE.','NAJPIERW PLAN. POTEM TRADE.'),('Spreads can widen right at the open.','Na otwarciu spready mogą się rozszerzyć.')],
 caps=['Azja jest <b>spokojna</b>.','Małe świece. <b>Wąski zakres.</b>','Potem <b>otwiera się Londyn</b>.','Na rynek <b>wchodzi wolumen</b>.','Pierwszy ruch może <b>zmylić</b>.','Potem rusza <b>właściwy ruch</b>.','Nie goń <b>pierwszej świecy</b>.','Czekaj na <b>swoją strefę</b>.','Czekaj na <b>zamknięcie</b>.',STOP,'Otwarcie = <b>większe ruchy</b>.']),
'daily_bias':dict(light=1,end=24.2,rep=[('What is<br>','Co to jest<br>'),('Which way is today leaning?</div>','Dokąd dziś skłania się cena?</div>'),("'YESTERDAY'","'WCZORAJ'"),("'TODAY'","'DZIŚ'"),("'HIGH'","'SZCZYT'"),("'LOW'","'DOŁEK'"),("'CLOSE'","'ZAMKNIĘCIE'"),('BIAS: UP ↑','BIAS ↑'),("'YOUR ZONE'","'STREFA'"),('NOT A PROMISE.','TO NIE OBIETNICA.'),("A close below yesterday's low changes it.",'Zamknięcie pod wczorajszym dołkiem to zmienia.')],
 caps=['Najpierw <b>jedno pytanie</b>.','Dokąd dziś <b>skłania się cena</b>?','Zacznij od <b>wczoraj</b>.','Zaznacz <b>szczyt</b> i <b>dołek</b>.','Zamknięcie było <b>blisko szczytu</b>.','Kupujący <b>mieli kontrolę</b>.','Dziś cena <b>się cofa</b>.','Czekaj na <b>swoją strefę</b>.','Czekaj na <b>zamknięcie</b>.',STOP,'Bias to <b>wskazówka</b>.']),
'equal_highs':dict(light=0,end=24.8,rep=[('What are<br>','Czym są<br>'),('equal highs?','równe szczyty?'),('Two tops at the same price.','Dwa szczyty na tej samej cenie.'),("'EQUAL HIGHS'","'RÓWNE SZCZYTY'"),('STOPS + BREAKOUT ORDERS','STOPY + ZLECENIA NA WYBICIE'),('CLOSES ABOVE','ZAMKNIĘCIE NAD'),("'BREAKOUT'","'WYBICIE'"),('CLOSES BELOW','ZAMKNIĘCIE POD'),('LEVEL TO WATCH','WAŻNY POZIOM')],
 caps=['Cena <b>zatrzymuje się tu</b>.','I znowu <b>w tym miejscu</b>.','Ta sama cena = <b>równe szczyty</b>.','Wygląda jak <b>sufit</b>.','Ale zlecenia są <b>tuż nad nim</b>.','Cena może <b>po nie sięgnąć</b>.','Nie goń <b>knota</b>.','Czekaj na <b>zamknięcie</b>.','Zamknięcie pod = <b>sweep</b>.','Nad czy pod? <b>Niech się zamknie.</b>','Wskazówka. <b>Nie obietnica.</b>']),
'trend_range':dict(light=1,end=24.4,rep=[('Trend or<br>','Trend czy<br>'),('range?','konsolidacja?'),('Know what gold is doing first.','Najpierw sprawdź, co robi złoto.'),('CEILING','SUFIT'),('FLOOR','PODŁOGA'),("'RANGE'","'KONSOLIDACJA'"),('CONTEXT FIRST','NAJPIERW KONTEKST')],
 caps=['Czy złoto jest <b>w trendzie</b>?','Wyższe szczyty. <b>Wyższe dołki.</b>','To jest <b>trend</b>.','Potem impet <b>słabnie</b>.','Cena idzie <b>w bok</b>.','Wyraźny <b>sufit</b>…','…i wyraźna <b>podłoga</b>.','To jest <b>konsolidacja</b>.','Trend? Patrz na <b>strukturę</b>.','Konsolidacja? Pilnuj <b>krawędzi</b>.','Dwa rynki. <b>Dwa plany.</b>','Sprawdź to <b>przed wejściem</b>.']),
}
ORDER=['trend_range','consolidation','risk_reward','london_open','daily_bias','equal_highs','multi_timeframe']
def build(n,tt=False):
    d=L[n]; h=open(f'{G}/lesson_{n}.html').read()
    m=re.search(r'const CAPS=(\[\[.*?\]\]);',h,re.S)
    times=re.findall(r"\[([\d.]+),([\d.]+),'(?:[^'\\]|\\.)*'\]",m.group(1)); assert len(times)==len(d['caps']),(n,len(times))
    h=h.replace(m.group(0),'const CAPS='+json.dumps([[float(a),float(b),c] for (a,b),c in zip(times,d['caps'])],ensure_ascii=False)+';')
    for a,b in d['rep']+[(ERISK,RISK)]:
        if a not in h: print('MISSING',n,a)
        h=h.replace(a,b)
    if n=='trend_range': h=re.sub(r'font-size="(\d+)"([^>]*>\$\{b\[1\]\})',r'font-size="${b[1].length>8?34:\1}"\2',h)
    k=ORDER.index(n)+1
    e=('Obserwuj po codzienne lekcje','AUREAN AXIS POLSKA') if tt else ('Skomentuj','„GOLD”')
    for a,b in [('__LIGHT__','true' if d['light'] else 'false'),('__KICK__',f'ZŁOTO OD PODSTAW · LEKCJA {k}'),('__E1__',e[0]),('__E2__',e[1])]: h=h.replace(a,b)
    return h,[float(a) for a,_ in times],d

PR='Handel na rynku forex i CFD wiąże się z wysokim ryzykiem. Ryzykuj tylko tyle, ile możesz stracić. Wyniki z przeszłości nie gwarantują przyszłych wyników. To nie jest porada inwestycyjna.'
PROMO={
'app':{"palette":"gold","logo":"logo_gold.png","logoW":300,"kicker":"APLIKACJA AUREAN AXIS","scenes":[
 {"cap":"Nauka tradingu <b>po polsku</b>?","obj":"phone"},{"cap":"Wszystko w <b>jednej aplikacji</b>.","obj":"grid"},{"cap":"Kurs <b>krok po kroku</b>.","obj":"chart"},{"cap":"Pytaj <b>trenera AI</b>.","obj":"bulb"},{"cap":"Dziennik <b>z twojego MT5</b>.","obj":"laptop"},{"cap":"Zasady, które <b>uczą dyscypliny</b>.","obj":"shield"},{"cap":"Zły dzień? <b>Zablokuj się.</b>","obj":"lock"},{"cap":"Społeczność <b>pod ręką</b>.","obj":"users"},{"cap":"Sprawdź <b>24h za darmo</b>.","obj":"coin","p":"24h"}],
 "end":{"icon":"chat","l1":"Skomentuj","l2":"„GOLD”"},"risk":"Aplikacja edukacyjna. Trading wiąże się z wysokim ryzykiem. Ryzykuj tylko tyle, ile możesz stracić. To nie jest porada inwestycyjna."},
'join':{"palette":"gold","logo":"logo_gold.png","logoW":300,"kicker":"AUREAN AXIS POLSKA","light":{"title":"Handlujesz złotem<br><span style='color:#A97B2C'>w pojedynkę?</span>","sub":"Nie musisz uczyć się sam."},"scenes":[
 {"cap":"Losowe porady. <b>Zero planu.</b>","obj":"chat"},{"cap":"Nikt nie sprawdza <b>twoich błędów</b>.","obj":"clock"},{"cap":"Dlatego jest <b>Aurean Axis</b>.","obj":"shield"},{"cap":"Sesje na żywo. <b>Codziennie.</b>","obj":"laptop"},{"cap":"Kurs <b>od podstaw</b>.","obj":"chart"},{"cap":"Aplikacja <b>po polsku</b>.","obj":"phone"},{"cap":"Ludzie, którzy <b>też się uczą</b>.","obj":"users"},{"cap":"Najpierw <b>edukacja</b>.","obj":"coin","p":"Nr 1"}],
 "end":{"icon":"chat","l1":"Skomentuj","l2":"„GOLD”"},"risk":PR}}
