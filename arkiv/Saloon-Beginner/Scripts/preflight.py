"""Verify the scenery during the Saloon countdown against the recorded booth sign."""
from facade import *
from ui import *
locked=cv.imread(str(BASE/'home4.png'),0)
def lobby_offset(f):
    a=four(f.gray)
    if a[0][2]>.96 and a[1][2]>.94 and abs(a[0][0]+62)<5 and abs(a[1][0]+73)<7 and abs(a[0][1])<=9:
        return (-189,round(1.7*a[0][1]+13),a[0][2]),(-111,a[0][1],a[1][2])
    if abs(a[-1][0]+72)<9 and abs(a[-1][1])<35 and a[-1][2]>.82 and abs(a[0][0]+40)<10 and a[0][2]>.80:
        return (-122,round(a[-1][1]/.59),a[0][2]),a[-1]
    if abs(a[0][0]+62)<9 and a[0][2]>.73:
        b=salon_home(f.gray)[1]
        if abs(b[0]+189)<16 and b[2]>.74 and abs(b[1])<=70:
            return b,a[-1]
        if abs(a[-1][0]+111)<7 and abs(a[-1][1])<36 and a[-1][2]>.85:
            return (-189,round(a[-1][1]/.59),a[0][2]),a[-1]
    sign=locate_on_ranch(f.gray,locked,(656,182,698,212),153,95)
    bench=locate_on_ranch(f.gray,locked,(664,486,708,536),153,95)
    if sign[2]>.85 and abs(sign[0]+112)<8 and abs(sign[1])<35 and abs(bench[0]+62)<9 and bench[2]>.74:
        return (-189,round(sign[1]/.59),bench[2]),sign
    if sign[2]>.90 and bench[2]>.88 and abs(sign[0])<45 and abs(sign[0]*.5-bench[0])<9 and abs(sign[1]*.84-bench[1])<7:
        return (round((sign[0]+1)/.59),round(sign[1]/.59),bench[2]),sign
    b=salon_home(f.gray)[1]
    mark=four(f.gray)[-1]
    if mark[2]<.91 or b[2]<.79 or abs(mark[0]-.59*b[0])>10 or abs(mark[1]-.59*b[1])>9:
        return None
    return b,mark
def setup_view(c,f,d):
    # Only for the non-playing countdown, before GO. Keep a common booth reference.
    if d['go'] or not d['scene'] or d['count']!=0:return False
    pos=lobby_offset(f)
    if pos is None:return False
    (x,y,_),(u,v,_)=pos
    front,adjacent=bench_pair(f.gray)
    if abs(x)<=10 and abs(y)<=10 and abs(u)<=6 and abs(v)<=5 and front[2]>.95 and adjacent[2]>.92 and abs(front[0])<=4 and abs(front[1])<=3 and max(abs(t) for t in adjacent[:2])<=6:
        c.confirmed=True
        return True
    if abs(x)<=7 and abs(y)<=4 and front[2]>.96 and adjacent[2]>.94 and 4<=abs(front[1])<=7 and abs(front[1]-adjacent[1])<=2:
        x,y=0,front[1]*2
    c.pics['setup'+str(c.adjusts)]=f
    d['booth_sign']=pos
    print('Saloon start',pos,flush=True)
    if abs(x)<=7 and abs(y)<=4 and abs(u)<=4 and abs(v)<=3:
        c.confirmed=True
        return True
    if c.adjusts>=3: return True
    # Fixed menu-view adjustments from the previously recorded return sequence.
    if abs(x+188)<22 and abs(y)<=70:
        cmd=(-.85,.25 if y>36 else .124 if y>=0 else -.202,.263)
    elif abs(x+122)<16 and abs(y)<=45:
        cmd=(-.77,.195,.242)
    elif abs(x+40)<15 and abs(y-21)<16:
        cmd=(-.56,.44,.151)
    elif abs(x-30)<15 and abs(y-14)<16:
        cmd=(.56,.44,.126)
    elif abs(x)<=8 and 13<=abs(y)<30:
        cmd=(0,math.copysign(.55,y),.163)
    elif abs(x)<=14 and 34<=abs(y)<=83:
        cmd=(0,math.copysign(.65,y),min(.32,.102+abs(y)*.00235))
    elif max(abs(x),abs(y))<=43:
        if abs(x)>=9 and abs(y)>=4:cmd=(math.copysign(.415,x),math.copysign(.297,y),.14)
        elif abs(x)>=abs(y):cmd=(math.copysign(.49,x),0,.136)
        else:cmd=(0,math.copysign(.49,y),.136)
    else:return True
    c.guard()
    c.adjusts+=1
    try:
        c.p.stick('right',cmd[0],cmd[1])
        sleep(cmd[2])
    finally:c.p.stick('right',0,0)
    sleep(.26)
    return False
