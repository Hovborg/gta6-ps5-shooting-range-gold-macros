"""Replay the saved Saloon Beginner sequence on the verified challenge screen only."""
from session import Session
from plan import load_plan,store,encode,save_new,digest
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

def load_traces():
    result={}
    for n,run in [(1,'230454_play100'),(2,'230454_play100'),(6,'230323_play100')]:
        p=store/'Afspillet'/('Skive-%02d'%n)/(run+'.json')
        origin=BASE/run/('stage%02d.json'%n)
        if digest(p)!=digest(origin):raise ValueError('Afspilning ændret')
        row=json.loads(p.read_bytes())
        assert row['stage']==n and row['phase']=='Bullseye'
        assert all(e['controller'] in ('tap','release','stick','press') and e['stage']==n for e in row['events'])
        result[n]=row
    return result
traces=load_traces()
def run_saved(c,budget=162,slots=3):
    start=c.start/1000
    c.commands=[]
    c.stage=0
    class RecordedPad:
        def __getattr__(self,key):
            def call(*args):
                t=ms()
                result=getattr(c.p,key)(*args)
                c.commands.append(dict(stage=c.stage,controller=key,values=args,at_ms=round(t-c.go_at,3),confirmed_ms=round(ms()-c.go_at,3)))
                return result
            return call
    ps=RecordedPad()
    s=c.s
    recorded=load_plan()[:slots]
    path=[item for r in recorded for item in (r['settings'],None)][:-1]
    milestones=[p['after_go_ms'] for p in recorded]
    if slots>=3:milestones[2:]=[11590,16380,21025,25940][:slots-2]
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
        if not d['panel'] or d['same_pixels']:
            print('Scene unknown',t,d,flush=True)
            return False
        planned=recorded[int(''.join(i for i in t if i.isdigit()))//2]['screen_slot_ms']
        d['late_by']=round(wait_ms(t0+planned),3)
        return True
    wait_ms(c.go_at+160)
    returns=[]
    def dock(n):
        t0=time.perf_counter()
        wp=[(0,0,0,0,0),(-188,13,-.85,.124,.263),(-40,21,-.56,.44,.151),(30,14,.56,.44,.126),(-122,20,-.77,.195,.242),(-84,22,-.687,.235,.22),(30,14,.56,.44,.126)]
        if not 1<=n<=len(wp):return False
        x0,y0,jx,jy,duration=wp[n-1]
        time.sleep(.29)
        for it in range(4):
            f=shot('home'+str(n)+'_'+str(it))
            g=gray(f)
            a,b,detail,d=salon_home(g)
            fourmark,other,sign=four(g)
            if b[2]>.80 and ((a[2]>.75 and abs(b[0]-a[0])<15 and abs(b[1]-a[1])<14) or (detail[2]>.85 and abs(b[0]-detail[0])<=16 and abs(b[1]-detail[1])<15)):
                # The two fixed upper windows stay visible after sunset.
                sign=(round(b[0]*.59),round(b[1]*.59),min(a[2],b[2]))
                window_pair=True
            else:window_pair=False
            valid=c.s.active(c.pics["home"+str(n)+"_"+str(it)]) and sign[2]>.93 and abs(sign[0]-.59*b[0])<9 and b[2]>.81 and (fourmark[2]>.82 or detail[2]>.80 or a[2]>.76 or other[2]>.82)
            if n==2 and it==0 and sign[2]>.93 and abs(sign[0]+111)<7 and abs(sign[1]-10)<9:
                valid=valid or (c.s.active(c.pics['home2_0']) and fourmark[2]>.88 and abs(b[0]+189)<12 and abs(b[1]-13)<13)
            if n>=3 and a[2]>.85 and detail[2]>.80 and abs(a[0]-b[0])<15 and abs(a[1]-b[1])<12:
                valid=valid or (c.s.active(c.pics["home"+str(n)+"_"+str(it)]) and sign[2]>.89 and fourmark[2]>.85)
            if window_pair and c.s.hud(c.pics["home"+str(n)+"_"+str(it)]):valid=True
            if n==2 and it==0 and abs(fourmark[0]+62)<7 and abs(b[0]+189)<15 and c.s.hud(c.pics["home2_0"]):
                valid=True
            print("Nr4",n,it,sign,fourmark,valid)
            returns.append([n,it,sign,fourmark,valid,round(time.perf_counter()-t0,3)])
            if not valid:
                # Require the live panel and numbered booth when it gets dark.
                active=c.pics["home"+str(n)+"_"+str(it)]
                if not c.s.hud(active):return False
                from preflight import lobby_offset
                secondary=lobby_offset(active)
                if secondary is not None:
                    b,sign=secondary
                elif not (sign[2]>.87 and fourmark[2]>.76 and abs(sign[0]-.59*b[0])<10):return False
            x,y=b[:2]
            if it>=1 and sign[2]>.95 and fourmark[2]>.95 and max(abs(t) for t in sign[:2])<=10 and max(abs(t) for t in fourmark[:2])<=6:
                # The two number 4 signs agree. A separate exact facade check still follows.
                return True
            if abs(sign[0])<=4 and abs(sign[1])<=5 and abs(x)<=8 and abs(y)<=9:
                return True
            if it==3:return False
            if it==0 and n==2 and abs(x+189)<25:
                cmd=(-.85,.124 if y>=0 else -.14,.263)
            elif it==0 and n>=3 and max(abs(x),abs(y))<=54 and max(abs(x),abs(y))>28:
                cmd=(.57*x/max(abs(x),abs(y)),.56*y/max(abs(x),abs(y)),.162)
            elif it==0 and duration and abs(x-x0)<22 and abs(y-y0)<15:
                cmd=(jx,jy,duration)
            elif max(abs(x),abs(y))<=28:
                if abs(x)>=9 and abs(y)>=4:cmd=(math.copysign(.415,x),math.copysign(.297,y),.14)
                elif abs(x)>=abs(y):cmd=(math.copysign(.49,x),0,.136)
                else:cmd=(0,math.copysign(.49,y),.136)
            else:return False
            ps.stick('right',cmd[0],cmd[1]);time.sleep(cmd[2]);ps.stick('right',0,0)
            time.sleep(.29)
        return False
    
    def fixed(i,n,begin):
        row=traces[n]
        t=str(i)
        before=shot(t+'a')
        first=c.events[-1]
        if not first['panel'] or first['same_pixels'] or num(before)<0:return 'scene'
        source=row['start_ms']
        for j,ev in enumerate(row['events']):
            due=begin+ev['at_ms']-source
            if ev['controller']=='tap' and due-ms()>=90:
                wait_ms(due-87)
                shot(t+'v'+str(j))
                if not c.events[-1]['panel']:return 'scene'
            if j==3 and n in (1,2):
                wait_ms(due-100)
                q=shot(t+'bonusPts')
                if not c.events[-1]['panel']:return 'scene'
                if num(q)==num(before)+1 and points_differ(before,q):return 'Bullseye'
            if wait_ms(due)>75:return 'late'
            c.guard()
            getattr(ps,ev['controller'])(*ev['values'])
        wait_ms(begin+row['elapsed']-15)
        result=shot(t+'c')
        return 'Bullseye' if num(result)==num(before)+1 and points_differ(before,result) else 'fejl'
    def pair(i,k):
        if not test(str(i)+'a'):return 'scene'
        ps.press('l2')
        time.sleep(k[0])
        if not test(str(i)+'b'):return 'scene'
        if i>=4:
            # From stage 3 replay the earlier validated VQ section.
            before=after=out[-1][1]
            if num(before)<0:return 'ukendt tal'
        else:
            if not test(str(i)+'bonus'):return 'scene'
            before=out[-1][1]
            if i==0:
                stable=[max([locate_on_ranch(gray(before),r,bx,14,14) for r in initial],key=lambda q:q[2]) for bx in [(693,557,735,614),(398,128,482,211),(917,492,1000,558)]]
                print('Plads 4',stable)
                x,y,z=stable[0]
                stand=(abs(x)<=6 and abs(y)<=8 and z>.90)
                if not stand and sum(abs(x)<=7 and abs(y)<=9 and z>.77 for x,y,z in stable)<2:return 'ukendt start'
            if num(before)<0:return 'ukendt tal'
            ps.tap('r2',.081)
            time.sleep(.134)
            ps.release('l2')
            time.sleep(.45)
            if not test(str(i)+'bonusPts'):return 'scene'
            after=out[-1][1]
            print('Trin',i//2+1,'bonus',combo(before),combo(after),'tal',num(after))
            if num(after)==num(before)+1 and points_differ(before,after):
                return 'Bullseye'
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
        c.events[-1]['facade']=list(pose)
        if num(out[-1][1])!=num(before):return 'tal skiftet'
        ps.tap('r2',.081)
        time.sleep(.135)
        ps.release('l2')
        time.sleep(k[1])
        result=shot(str(i)+'c')
        return 'Bullseye' if num(result)==num(before)+1 and points_differ(after,result) else 'fejl'
    for i in range(0,len(path),2):
        if time.perf_counter()-start>54:break
        k=path[i].copy()
        c.stage=i//2+1
        begin=ms()
        status=fixed(i,c.stage,begin) if c.stage in traces else pair(i,k)
        c.res.append([i,status])
        record=dict(stage=c.stage,phase=status,settings=k,elapsed=round(ms()-begin,3),start_ms=round(begin-c.go_at,2),events=[ev for ev in c.commands if ev['stage']==c.stage])
        save_new(c.dir/('stage%02d.json'%c.stage),encode(record))
        if status=='Bullseye':
            p=store/'Afspillet'/('Skive-%02d'%c.stage)
            p.mkdir(exist_ok=True,parents=True)
            saved=p/(c.dir.name+'.json')
            save_new(saved,encode(record))
            seal=p/'Fast.sha256'
            if not seal.exists():save_new(seal,(digest(saved)+'  '+saved.name+'\n').encode())
        c.stage=0
        ps.release_all()
        print(i//2+1,status)
        if status in ('scene','late'):
            time.sleep(.87)
            f,d=c.snap('check'+str(i),True)
            if not d['panel'] or s.paused(f) or s.paused_restart(f) or s.restart(f):break
        if status in ('afvigelse','ukendt start','ukendt tal','tal skiftet'):time.sleep(.47)
        back=dock(1+i//2)
        if not back:
            print('Nr4 afviger. Næste trin kontrolleres særskilt.')
            f,d=c.snap('recheck'+str(i),True)
            if not d['panel'] or s.paused(f) or s.paused_restart(f) or s.restart(f):break
        if i+1<len(path):
            next_due=c.go_at+milestones[i//2+1]
            skew=wait_ms(next_due)
            c.events[-1]['next_delay_ms']=round(skew,2)
            if skew>260:print('Forsinkelse',round(skew))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--saloon',action='store_true')
    parser.add_argument('--slots',type=int,choices=[1,2,3,4,5,6],default=6)
    parser.add_argument('--budget',type=int,choices=[162,100,65],default=100)
    args=parser.parse_args()
    for i in range(1,7): booth_check(i,cv.imread(str(root/('ty'+str(2*i-2)+'p.png'))))
    if args.saloon:
        c=Session('locked'+str(args.budget))
        from preflight import setup_view
        c.prepare_view=setup_view
        c.run(lambda state:run_saved(state,args.budget,args.slots))
        print('Summary',getattr(c,'res',[]))
if __name__=='__main__':main()
