"""Play one round on a confirmed GTA VI Market Intermediate score screen."""
from fruit import *
from fruitrow import play_row
from session import Session
from time import sleep
import json

def attempt():
    c=Session('fruit')
    log=[]
    def frame(name):
        c.guard()
        f=capture(p)
        a=f.bgr
        t=market_ms(a)
        c.pics[name]=f
        log.append([name,t,sprites(a),round(f.received-c.start)])
        return f,a,t
    with viewer() as p:
        assert not p.playing()
        f,a,t=frame('start')
        initial=menu(f.gray)
        if timeout(a) and similar(f.gray,(1164,647,1258,668),waiting()[1])<.80:
            p.tap('up',.076)
            sleep(.74)
            f,a,t=frame('woken')
        restart=timeout(a) and normscore(contrast(f.gray[647:668,1164:1258]),contrast(waiting()[1][647:668,1164:1258]))>.84
        setup=cv.imread(str(BASE/'fruitReal.png'),0)
        accept=all(similar(f.gray,box,setup)>.91 for box in ((575,101,848,246),(773,380,922,410),(544,665,733,704)))
        if any(similar(f.gray,(936,100,1260,249),cv.imread(str(BASE/(q+'.png')),0))>.94 for q in ['031752_fruit/pause','fruitReal12']):
            p.tap('right',.08)
            sleep(.4)
            f,a,t=frame('selected')
        chosen=similar(f.gray,(936,100,1260,249),cv.imread(str(BASE/'fruitReady1.png'),0))>.954
        if not (initial or restart or accept or chosen):
            print('Unknown menu')
            c.save()
            return
        try:
            p.tap('l1' if accept else 'cross',.083)
            c.start=ms()
            sleep(2.6)
            i=0
            last=None
            while ms()-c.start<13000:
                c.guard()
                f=capture(p)
                a=f.bgr
                t=market_ms(a)
                if i%16==0:c.pics['wait'+str(i)]=f
                i+=1
                if t is not None:
                    if last is not None and last<t<2400:break
                    last=t
                elif opening(a):
                    t=0
                    break
                sleep(.018)
            else:
                print('No confirmed start')
                return
            c.pics['go']=f
            print('Market',t,'ms',flush=True)
            prev=t
            scored=0
            for idx in range(5):
                tag='f'+str(idx)
                if idx==0:f,a,t=frame(tag+'a')
                if idx==0 and t is None and opening(a):t=0
                if t is None or t<prev-500 or t>7500:break
                if idx==0:
                    p.press('l2')
                    sleep(.46)
                else:
                    try:
                        p.stick('right',.996,-.083 if idx==1 and y<339 else 0)
                        sleep((0,.281,.282,.289,.28)[idx])
                    finally:p.stick('right',0,0)
                    sleep(.175)
                f0,b,t0=frame(tag+'b')
                if t0 is None and centered(b) is not None:
                    sleep(.036)
                    f0,b,t0=frame(tag+'time')
                value,character,x,y=sprites(b)
                if t0 is not None and 0<t0<7000 and value>=.635 and abs(x-640)<54 and 292<y<375 and centered(b) is None:
                    c.guard()
                    dx=0 if abs(x-640)<11 else (1 if x>640 else -1)
                    dy=-1 if y<321 else 0
                    if dx or dy:
                        try:
                            p.stick('right',dx*(.62 if dy else .88),dy*(.66 if dx else .86))
                            sleep(.161 if abs(x-640)<34 else .197)
                        finally:p.stick('right',0,0)
                        sleep(.22)
                        f0,b,t0=frame(tag+'nudge')
                if t0 is not None and t<t0<7980 and centered(b) is None:
                    sleep(.14)
                    f0,b,t0=frame(tag+'c')
                fruit=centered(b)
                print(idx,t0,sprites(b),fruit,flush=True)
                if t0 is None or not 0<t0<7980 or fruit is None or f0.key==f.key or ms()-f0.received>90:break
                if t0<=t and not advances(f,t,f0,t0):break
                c.guard()
                p.tap('r2',.078)
                scored+=1
                prev=t0
                sleep(.074 if idx<4 else .61)
                f,a,t=frame(tag+'d')
                if t is None or t<prev-500 or scored>=5:break
            if scored==5:
                sleep(.48)
                f,a,t=frame('newrow')
                if t is not None and badge(0,a)[0]<.65:
                    sleep(.19)
                    f,a,t=frame('newrow2')
                if t is not None and 0<t<10000 and badge(0,a)[0]>.65:
                    play_row(c,p)
            p.release_all()
            sleep(.56)
            f,a,t=frame('end')
            if t is not None and t>0:
                p.tap('options',.085)
                sleep(.91)
                frame('pause')
            else:
                sleep(1.25)
                frame('finish')
        finally:
            p.release_all()
            c.events=log
            c.save()
            print('frames',log[-9:])

if __name__=='__main__':attempt()
