"""Second row of the Market Intermediate fruit stand minigame."""
from fruit import *
from session import Session

def slot(c,p,j,tag):
    c.guard()
    f=capture(p)
    a=f.bgr
    c.pics[tag]=f
    v,x,y=badge(j,a)
    t=market_ms(a)
    print(tag,t,v,x,y)
    if t is None or t<=0 or t>=28500:return
    if v<.625 or abs(x-640)>61 or abs(y-354)>34:return
    return f,t,x-640,y-358

def play_row(c,p,start=0):
    for j in range(start,6):
        state=slot(c,p,j,'far'+str(j))
        if not state:return
        f,t,x,y=state
        for i in range(2):
            if abs(x)<=10 and abs(y)<=(8 if j in (1,2,4) else 12):break
            c.guard()
            if abs(x)>=9:
                dx=np.sign(x)*(.925 if abs(x)>34 else .72)
                dy=np.sign(y)*min(.66,.035*abs(y)) if abs(y)>7 else 0
                dur=.177 if abs(x)>39 else .166 if abs(x)>26 else .147 if abs(x)>19 else .128
            else:
                dx=0
                dy=np.sign(y)*.78
                dur=.196 if abs(y)>20 else .169
            try:
                p.stick('right',float(dx),float(dy))
                sleep(dur)
            finally:p.stick('right',0,0)
            sleep(.189)
            state=slot(c,p,j,'far'+str(j)+'x'+str(i))
            if not state:return
            g,u,x,y=state
            if not advances(f,t,g,u):return
            f,t=g,u
        if abs(x)>11 or abs(y)>13 or ms()-f.received>99:return
        c.guard()
        p.tap('r2',.078)
        sleep(.068)
        h=capture(p)
        c.pics['post'+str(j)]=h
        if j==5 or market_ms(h.bgr) is None:return
        try:
            p.stick('right',-.938,.24 if j==4 else .03)
            sleep((.194,.198,.225,.194,.182)[j])
        finally:p.stick('right',0,0)
        sleep(.189)

def resume(previous,n):
    c=Session('fruitpart')
    with viewer() as p:
        assert not p.playing()
        f=capture(p)
        assert similar(f.gray,(936,100,1260,249),cv.imread(str(BASE/previous/'pause.png'),0))>.9
        try:
            p.tap('options',.08)
            sleep(1.11)
            f=capture(p)
            a=f.bgr
            c.pics['initial']=f
            t=market_ms(a)
            print('record',t)
            if t is not None and 2500<t<26000:
                p.press('l2')
                sleep(.47)
                play_row(c,p,n)
        finally:
            p.release_all()
            sleep(.71)
            c.pics['end']=capture(p)
            if market_ms(c.pics['end'].bgr) is not None:
                p.tap('options',.08)
                sleep(.9)
                c.pics['pause']=capture(p)
            c.save()

if __name__=='__main__':resume(sys.argv[1],int(sys.argv[2]))
