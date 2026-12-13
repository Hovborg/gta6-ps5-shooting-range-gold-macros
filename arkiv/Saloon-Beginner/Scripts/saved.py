"""Replay the saved Saloon Beginner sequence on the verified challenge screen only."""
from session import Session
from facade import *
import json
import argparse
from ui import Saloon,points_differ
sys.path.insert(0,str(root))
from saloon_check import compare as booth_check
ctr=(1234,518,1250,541)
ns=[part(read(f),ctr) for f in ('sz0p','sz0c','sz2c','snend','tr6c','tv8c','ty10c','ub16c')]
def num(frame):
    q=part(gray(frame),ctr)
    m=[match(q,t) for t in ns]
    return int(np.argmax(m)) if max(m)>.87 else -1

def combo(f):
    bar=f[577:585,1118:1258].astype(np.int16)
    width=int(np.sum(((bar[:,:,2]-bar[:,:,1])>35).sum(axis=0)>=4))
    return int(round(width/28)) if abs(width-28*round(width/28))<=4 else -1
def first_tap_ok(before,after,expect):
    return num(before)==num(after)==expect and combo(before) in range(5) and combo(after)==(combo(before)+1)%5 and points_differ(before,after)

def run_saved(c,budget=162,slots=3):
    start=c.start/1000
    ps=c.p
    s=c.s
    path=json.loads((root/'saloon/wn.json').read_bytes())['steps'][:slots*2-1]
    out=[]
    c.res=[]
    def shot(t):
        f,d=c.snap(t,True)
        a=f.bgr
        out.append((t,a))
        return a
    def test(t):
        t0=ms()
        shot(t)
        d=c.events[-1]
        if (not d['scene'] or d['same_pixels']) and d['panel']:
            wait_ms(t0+45)
            shot(t+'next')
            d=c.events[-1]
        if not d['scene'] or d['same_pixels']:
            print('Scene unknown',t,d,flush=True)
            return False
        d['late_by']=round(wait_ms(t0+budget),3)
        return True
    wait_ms(c.go_at+160)
    returns=[]
    def dock(n):
        t0=time.perf_counter()
        wp=[(0,0,0,0,0),(-188,13,-.85,.124,.263),(-40,21,-.56,.44,.151),(30,14,.56,.44,.126),(-122,20,-.77,.195,.242),(-84,22,-.687,.235,.22),(30,14,.56,.44,.126)]
        if not 1<=n<=len(wp):return False
        x0,y0,jx,jy,duration=wp[n-1]
        time.sleep(.29)
        for it in range(3):
            f=shot('home'+str(n)+'_'+str(it))
            g=gray(f)
            a,b,detail,d=salon_home(g)
            fourmark,other,sign=four(g)
            valid=c.s.active(c.pics["home"+str(n)+"_"+str(it)]) and sign[2]>.93 and abs(sign[0]-.59*b[0])<9 and b[2]>.81 and (fourmark[2]>.82 or detail[2]>.80 or a[2]>.76 or other[2]>.82)
            print("Nr4",n,it,sign,fourmark,valid)
            returns.append([n,it,sign,fourmark,valid,round(time.perf_counter()-t0,3)])
            if not valid: return False
            x,y=b[:2]
            if abs(sign[0])<=4 and abs(sign[1])<=5 and abs(x)<=8 and abs(y)<=9:
                return True
            if it==2:return False
            if it==0 and duration and abs(x-x0)<22 and abs(y-y0)<15:
                cmd=(jx,jy,duration)
            elif max(abs(x),abs(y))<=28:
                if abs(x)>=9 and abs(y)>=4:cmd=(math.copysign(.415,x),math.copysign(.297,y),.14)
                elif abs(x)>=abs(y):cmd=(math.copysign(.49,x),0,.136)
                else:cmd=(0,math.copysign(.49,y),.136)
            else:return False
            ps.stick('right',cmd[0],cmd[1]);time.sleep(cmd[2]);ps.stick('right',0,0)
            time.sleep(.29)
        return False
    
    def pair(i,k):
        if not test(str(i)+'a'):return 'scene'
        ps.press('l2')
        time.sleep(k[0])
        if not test(str(i)+'b'):return 'scene'
        if not test(str(i)+'bonus'):return 'scene'
        before=out[-1][1]
        if i==0:
            stable=[max([locate_on_ranch(gray(before),r,bx,14,14) for r in initial],key=lambda q:q[2]) for bx in [(693,557,735,614),(398,128,482,211),(917,492,1000,558)]]
            print('Plads 4',stable)
            if any(abs(x)>5 or abs(y)>6 or z<.77 for x,y,z in stable):return 'ukendt start'
        if num(before)<0:return 'ukendt tal'
        ps.tap('r2',.081)
        time.sleep(.134)
        ps.release('l2')
        time.sleep(.45)
        if not test(str(i)+'bonusPts'):return 'scene'
        after=out[-1][1]
        print('Trin',i//2+1,'bonus',combo(before),combo(after),'tal',num(after))
        if not first_tap_ok(before,after,num(before)):return 'uden registrering'
        ps.press('l2')
        time.sleep(k[0])
        if not test(str(i)+'return'):return 'scene'
        ps.stick('right',0,-k[2])
        time.sleep(k[3])
        ps.stick('right',0,0)
        time.sleep(.165)
        if not test(str(i)+'p'):return 'scene'
        pose=booth_check(i//2+1,out[-1][1])
        print('Kamerakontrol',pose)
        if not pose[0]:return 'afvigelse'
        if num(out[-1][1])!=num(before):return 'tal skiftet'
        ps.tap('r2',.081)
        time.sleep(.135)
        ps.release('l2')
        time.sleep(k[1])
        result=shot(str(i)+'c')
        return 'Bullseye' if num(result)==num(before)+1 and points_differ(after,result) else 'fejl'
    for i in range(0,len(path),2):
        if time.perf_counter()-start>54:break
        status=pair(i,path[i])
        c.res.append([i,status])
        ps.release_all()
        print(i//2+1,status)
        if status=='scene': break
        t0=time.perf_counter()
        if status in ('afvigelse','ukendt start','ukendt tal','tal skiftet'):time.sleep(.47)
        back=dock(1+i//2)
        if not back:
            print('Nr4 ikke genfundet')
            break
        if i+1<len(path):time.sleep(max(0,path[i+1]-(time.perf_counter()-t0)))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--saloon',action='store_true')
    parser.add_argument('--slots',type=int,choices=[1,2,3],default=3)
    parser.add_argument('--budget',type=int,choices=[162,100,65],default=162)
    args=parser.parse_args()
    for i in range(1,4): booth_check(i,cv.imread(str(root/('ty'+str(2*i-2)+'p.png'))))
    if args.saloon:
        c=Session('saved'+str(args.budget))
        c.run(lambda state:run_saved(state,args.budget,args.slots))
        print('Summary',getattr(c,'res',[]))
if __name__=='__main__':main()
