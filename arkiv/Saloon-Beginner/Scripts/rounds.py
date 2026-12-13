"""Replay the saved Saloon Beginner sequence on the verified challenge screen only."""
from session import Session
from plan import load_plan,store,encode,save_new,digest
from facade import *
import json
import argparse
from ui import Saloon,points_differ,double_label,label
from score_guard import read_score,gain,templates,confidence,MIN_SCENE
sys.path.insert(0,str(root))
from saloon_check import compare as booth_check
ctr=(1234,518,1250,541)
ns=[part(read(f),ctr) for f in ('sz0p','sz0c','sz2c','snend','tr6c','tv8c','ty10c','ub16c')]
ns.extend(part(cv.imread(str(BASE/'232213_round100'/(f+'.png')),0),ctr) for f in ('16c','18c'))
idle_view=cv.imread(str(BASE/'231034_round100/12p.png'),0)
def waiting_view(frame):
    # The unshifted Saloon windows at booth 4 indicate a replay without a game transition.
    dx,dy,c=locate_on_ranch(gray(frame),idle_view,(646,340,830,454),38,73)
    return abs(dx)<20 and abs(dy)<58 and c>.78
def num(frame):
    g=gray(frame)
    q=part(g,ctr)
    m=[match(q,t) for t in ns]
    return (10 if match(label(g),double_label)>.87 else 0)+int(np.argmax(m)) if max(m)>.87 else -1

def combo(f):
    bar=f[577:585,1118:1258].astype(np.int16)
    width=int(np.sum(((bar[:,:,2]-bar[:,:,1])>35).sum(axis=0)>=4))
    return int(round(width/28)) if abs(width-28*round(width/28))<=4 else -1
def first_tap_ok(before,after,expect):
    return num(before)==num(after)==expect and combo(before) in range(5) and combo(after)==(combo(before)+1)%5 and points_differ(before,after)

def load_traces():
    result={}
    for n,run in [(1,'230454_play100'),(2,'230454_play100'),(3,'230859_locked100'),(4,'230859_locked100'),(5,'230859_locked100'),(6,'231858_round100'),(7,'232852_round100'),(8,'231503_round100'),(9,'231503_round100')]:
        p=store/'Afspillet'/('Skive-%02d'%n)/(run+'.json')
        origin=BASE/run/('stage%02d.json'%n)
        if digest(p)!=digest(origin):raise ValueError('Afspilning ændret')
        row=json.loads(p.read_bytes())
        assert row['stage']==n and row['phase']=='Bullseye'
        assert all(e['controller'] in ('tap','release','stick','press') and e['stage']==n for e in row['events'])
        result[n]=row
    return result
traces=load_traces()
def timing_variant(n,hold_ms):
    row=json.loads(json.dumps(traces[n]))
    events=row['events']
    if events[1]['controller']!='stick' or events[2]['controller']!='stick':raise ValueError(n)
    diff=hold_ms-(events[2]['at_ms']-events[1]['at_ms'])
    for event in events[2:]:event['at_ms']+=diff
    row['elapsed']+=diff
    traces[n]=row
timing_variant(8,201)
def run_saved(c,budget=162,slots=3,*,saloon_bonus=False):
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
    more=json.loads((root/'saloon/vd.json').read_bytes())['steps'][12::2]
    for num_step,entry in enumerate(more[:max(0,slots-6)],7):
        recorded.append(dict(stage=num_step,settings=entry,after_go_ms=0,screen_slot_ms=162,mode='VD'))

    path=[item for r in recorded for item in (r['settings'],None)][:-1]
    milestones=[p['after_go_ms'] for p in recorded]
    if slots>=3:milestones[2:]=[11590,16380,21025,25710,32750,35800,41700,44520,49450,53200][:slots-2]
    if saloon_bonus:
        from gold import bonus_steps,calendar
        milestones=calendar(milestones)
        timing_variant(6,237)
    for n,t in ((6,.225),(7,.239),(8,.201),(10,.26),(11,.26),(12,.26)):
        if n<=slots:recorded[n-1]['settings'][3]=t
    out=[]
    c.res=[]
    def shot(t):
        f,d=c.snap(t,True)
        a=f.bgr
        out.append((t,a))
        return a
    def verified(t,frame):
        state=c.events[-1]
        score=read_score(frame)
        quality=confidence(t,frame)
        state.update(stage_similarity=round(quality,4),actual_score=score)
        return state['panel'] and not state['same_pixels'] and score is not None and quality>MIN_SCENE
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
    bench,adjacent=bench_pair(c.pics['go'].gray)
    print('Plads 4 og 3',bench,adjacent)
    c.events[-1]['bench_pair']=[bench,adjacent]
    from gold import recorded_pose
    if (bench[2]<.95 or adjacent[2]<.92 or abs(bench[0])>4 or abs(bench[1])>3 or max(abs(t) for t in adjacent[:2])>6) and not (saloon_bonus and recorded_pose(c.pics['go'].gray)):
        print('Start ved plads 4 afviger',bench,adjacent)
        return
    returns=[]
    def dock(n):
        t0=time.perf_counter()
        wp=[(0,0,0,0,0),(-188,13,-.85,.124,.263),(-40,21,-.56,.44,.151),(30,14,.56,.44,.126),(-122,20,-.77,.195,.242),(-84,22,-.687,.235,.22),(30,14,.56,.44,.126)]
        if not 1<=n<=12:return False
        wp=wp+[(0,0,0,0,0)]*5
        x0,y0,jx,jy,duration=wp[n-1]
        time.sleep(.8 if saloon_bonus and n==6 else .61 if saloon_bonus and n==3 and '4bonus' in c.pics else .29)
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
            if saloon_bonus and n==6 and it==0 and s.hud(c.pics['home6_0']):
                ref=cv.imread(str(BASE/'030657_gold13/end.png'),0)
                marks=[locate_on_ranch(g,ref,bb,35,48) for bb in [(405,185,481,264),(629,194,714,268),(610,470,684,549)]]
                if all(hit>.78 and abs(dx)<9 and abs(dy)<=14 for dx,dy,hit in marks):
                    c.guard()
                    ps.stick('right',-.687,.235)
                    time.sleep(.22)
                    ps.stick('right',0,0)
                    time.sleep(.29)
                    continue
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
            if n==9 and it==1 and abs(sign[0])<=12 and abs(sign[1])<=12 and max(abs(t) for t in fourmark[:2])<=8 and fourmark[2]>.96:
                return True
            if n in (7,9) and it>=1 and abs(x)<=12 and abs(y)<=12 and ((max(abs(t) for t in fourmark[:2])<=8 and fourmark[2]>.96) or (window_pair and b[2]>.87 and a[2]>.82)):
                return True
            if it>=1 and sign[2]>.95 and fourmark[2]>.95 and max(abs(t) for t in sign[:2])<=10 and max(abs(t) for t in fourmark[:2])<=6:
                # The two number 4 signs agree. A separate exact facade check still follows.
                return True
            if abs(sign[0])<=4 and abs(sign[1])<=5 and abs(x)<=8 and abs(y)<=9:
                return True
            if it==3:return False
            if it==0 and saloon_bonus and n==3 and abs(x+54)<9 and abs(y)<13:
                cmd=(-.63,.011*y,.187)
            elif it==0 and saloon_bonus and n==5 and abs(x+124)<12 and abs(y-16)<12:
                cmd=(-.755,.145,.234)
            elif it==0 and n>=6 and 54<abs(x)<140 and abs(y)<65:
                cmd=(math.copysign(.75,x),max(-.28,min(.28,y*.008)),.128+.001*abs(x))
            elif it==0 and n==2 and abs(x+189)<25:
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
    
    def fixed(i,n,begin,retry=True):
        row=traces[n]
        t=str(i)
        before=shot(t+'a')
        first=c.events[-1]
        if not first['panel'] or first['same_pixels'] or (n<=5 and num(before)<0):return 'scene'
        if saloon_bonus and n in bonus_steps:
            from gold import advance
            phase=advance(c,n,t,before,begin,ps,shot)
            if phase!='ready':return phase
            begin=ms()
        source=row['start_ms']
        for j,ev in enumerate(row['events']):
            due=begin+ev['at_ms']-source
            if ev['controller']=='tap':
                if due-ms()<65:return 'late'
                wait_ms(due-87)
                glimpse=shot(t+'v'+str(j))
                if not verified(t+'v'+str(j),glimpse):
                    if saloon_bonus and n==2 and j==1 and retry and c.events[-1]['panel'] and gain(before,glimpse)==0 and num(glimpse)==1:
                        from gold import second_offset
                        optional=second_offset(glimpse)
                        if optional:
                            c.guard()
                            ps.stick('right',0,-1)
                            time.sleep(optional)
                            ps.stick('right',0,0)
                            time.sleep(.237)
                            view=shot('2return')
                            if not verified('2v1',view) or gain(before,view)!=0:return 'afvigelse'
                            shift=ms()+45-due
                            begin+=shift
                            due+=shift
                        else:
                            ps.release('l2')
                            c.pics['2v1first']=c.pics['2v1']
                            time.sleep(.46)
                            return fixed(i,n,ms(),False)
                    else:return 'afvigelse'
                if n>5 and waiting_view(glimpse):return 'tom visning'
            if j==3 and n in (1,2):
                wait_ms(due-100)
                q=shot(t+'bonusPts')
                if not c.events[-1]['panel']:return 'scene'
                if num(q)==num(before)+1 and points_differ(before,q):return 'Bullseye'
                if gain(before,q)!=25:return 'uden registrering'
            if wait_ms(due)>75:return 'late'
            c.guard()
            getattr(ps,ev['controller'])(*ev['values'])
        wait_ms(begin+row['elapsed']-15)
        result=shot(t+'c')
        anchor=c.pics[t+'bonusPts'].bgr if saloon_bonus and n in bonus_steps else before
        return 'Bullseye' if num(before)>=0 and num(result)==num(before)+1 and points_differ(anchor,result) else ('point' if points_differ(anchor,result) else 'fejl')
    def pair(i,k):
        if not test(str(i)+'a'):return 'scene'
        ps.press('l2')
        second_window=(i==22 and c.res[-1]==[20,'Bullseye'])
        time.sleep(k[0])
        if not test(str(i)+'b'):return 'scene'
        if i>=4:
            # From stage 3 replay the earlier validated VQ section.
            before=after=out[-1][1]
            if num(before)<0 and not c.events[-1]['panel']:return 'ukendt tal'
            if i>=20:
                if second_window and not verified('22b',before):return 'afvigelse'
                if waiting_view(before):return 'tom visning'
                print('Saloon vindue', 'B' if second_window else 'A')
                ps.stick('right',-.54 if second_window else .16,-1)
                time.sleep(.268 if second_window else k[3])
                ps.stick('right',0,0)
                time.sleep(.165)
                if not test(str(i)+'p'):return 'scene'
                if not second_window and not verified(str(i)+'p',out[-1][1]):return 'afvigelse'
                tick=ms()
                ps.tap('r2',.081)
                wait_ms(tick+508)
                after=shot(str(i)+'c')
                ps.release('l2')
                time.sleep(.43)
                if not c.events[-1]['panel']:return 'scene'
                if num(before)>=0 and num(after)==num(before)+1 and points_differ(before,after):
                    return 'Bullseye'
                return 'point' if points_differ(before,after) else 'fejl'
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
        if not verified(str(i)+'p',out[-1][1]):return 'afvigelse'
        if i>=10 and waiting_view(out[-1][1]):return 'tom visning'
        if i<10:
            pose=booth_check(i//2+1,out[-1][1])
            c.events[-1]['facade']=list(pose)
        if num(out[-1][1])!=num(before):return 'tal skiftet'
        ps.tap('r2',.081)
        time.sleep(.135)
        ps.release('l2')
        time.sleep(k[1])
        result=shot(str(i)+'c')
        return 'Bullseye' if num(before)>=0 and num(result)==num(before)+1 and points_differ(after,result) else ('point' if points_differ(after,result) else 'fejl')
    for i in range(0,len(path),2):
        if ms()-c.go_at>55800:break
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
        if status in ('afvigelse','ukendt start','ukendt tal','tal skiftet','tom visning','uændret','mangler bonus','bonus ukendt'):time.sleep(.47)
        back=dock(1+i//2)
        if status not in ('point','Bullseye') or (i<6 and status!='Bullseye' and not saloon_bonus) or (i==2 and '2c' not in c.pics and not saloon_bonus):
            c.restart_opening=back and i<6 and status in ('point','Bullseye')
            print('Stop ved første afvigelse',i//2+1,status)
            break
        if not back:
            print('Nr4 afviger. Næste trin kontrolleres særskilt.')
            f,d=c.snap('recheck'+str(i),True)
            if not d['panel'] or s.paused(f) or s.paused_restart(f) or s.restart(f):break
        if i+1<len(path):
            next_due=c.go_at+milestones[i//2+1]
            skew=wait_ms(next_due)
            c.events[-1]['next_delay_ms']=round(skew,2)
            if skew>260:print('Forsinkelse',round(skew))
    if slots==12 and len(c.res)>=11 and ms()-c.go_at>50000:
        while ms()-c.go_at<62500:
            c.guard()
            time.sleep(.15)
        c.snap('result',True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--saloon',action='store_true')
    parser.add_argument('--slots',type=int,choices=range(1,13),default=12)
    parser.add_argument('--budget',type=int,choices=[162,100,65],default=100)
    args=parser.parse_args()
    for tag in ('0v1','0v6','2v1','2v6','4v3','6v3','8v3','10v3','12v3','14v3','16v3','18p','20p','22b'):
        if not templates(tag):raise RuntimeError('Manglende billede '+tag)
    for i in range(1,7): booth_check(i,cv.imread(str(root/('ty'+str(2*i-2)+'p.png'))))
    if args.saloon:
        from preflight import setup_view
        for retry in range(3):
            c=Session('round'+str(args.budget))
            c.prepare_view=setup_view
            c.run(lambda state:run_saved(state,args.budget,args.slots))
            print('Summary',getattr(c,'res',[]))
            if not getattr(c,'restart_opening',False) or 'restart' not in c.pics or not c.s.paused_restart(c.pics['restart']):break
if __name__=='__main__':main()
