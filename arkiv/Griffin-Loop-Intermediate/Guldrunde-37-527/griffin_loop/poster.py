"""Lokal ankomst, kamerajustering og afgang på Intermediate."""
from math import hypot,dist
import numpy as np
from .post import camera
from .runde import Lost
from .afgang4 import variant
from .fields import stick
from .kontrol import (active,hud_stage,clusters,cues,angle,north,delta,rotation,
                     safe_hud,world,same,closed,get_pose,path_point,summary)
# Kun et målt stop kan godkendes. Den næste ankomst måles fra den visuelle post.
SITES=(1,2,3,4,5,7)
def inspect(g,name,f):
    g.io.mark(name+str(g.site),f)
    g.io.log(name,g.site,summary(f))
def approach(g,t):
    io,s=g.io,g.site
    g.phase('ankomst')
    limit=io.now()+2.1
    prev=None
    seen=set()
    after=t+io.legs[s].seconds+.03
    while io.now()<limit:
        f=io.frame(after)
        if safe_hud(f) and north(f) and (hud_stage(f) or clusters(f)):
            inspect(g,'ankomst',f)
            return
        pose=get_pose(f) if safe_hud(f) else None
        if prev and pose and same(prev,pose) and io.now()>t+io.legs[s].seconds+(.33 if s==4 else .395):
            if s==5 and dist(pose['p'],(16,13))<6 and abs(pose['h']-51)<7 and 'bordok' not in seen:
                seen.add('bordok')
                io.mark('bordok5',f)
                after=io.pulse('l1',.095)+.34
                prev=None
                limit=after+.77
                continue
            if s==5 and dist(pose['p'],(29,13))<8 and abs(pose['h']-51)<7 and 'bord' not in seen:
                seen.add('bord')
                io.mark('bord5',f)
                after=io.pulse('step',.395,.94,-.235)+.34
                prev=None
                limit=after+.77
                continue
            if s==2 and dist(pose['p'],(33,31))<9 and abs(pose['h']+38)<8 and 'midt2' not in seen:
                seen.add('midt2')
                io.mark('lang2',f)
                after=io.pulse('step',.46,.41,-.92)+.36
                prev=None
                limit=after+.9
                continue
            if s==2 and dist(pose['p'],(52,43))<9 and abs(pose['h']+55)<4 and 'ind2' not in seen:
                seen.add('ind2')
                io.mark('skraa2',f)
                t=io.leg('ind2')-io.legs[s].seconds+io.legs['ind2'].seconds
                limit=io.now()+2
                after=io.now()+.07
                prev=None
                continue
            if s==4 and dist(pose['p'],(139,48))<12 and abs(pose['h']-2)<9 and 'ind4b' not in seen:
                seen.add('ind4b')
                io.mark('lang4',f)
                t=io.leg('ind4b')-io.legs[s].seconds+io.legs['ind4b'].seconds
                limit=io.now()+1.47
                after=io.now()+.14
                prev=None
                continue
            if s==4 and dist(pose['p'],(125,61))<16 and abs(pose['h']-12)<7 and 'ind4' not in seen:
                seen.add('ind4')
                io.mark('skraa4',f)
                t=io.leg('ind4')-io.legs[s].seconds+io.legs['ind4'].seconds
                limit=io.now()+1.57
                after=io.now()+.16
                prev=None
                continue
            if s==4 and dist(pose['p'],(8,45))<13 and abs(pose['h']-66)<11 and 'frem' not in seen:
                seen.add('frem')
                io.mark('frembred4',f)
                after=io.pulse('step',.489,.409,-.95)+.3
                limit=after+.77
                prev=None
                continue
            if s==4 and dist(pose['p'],(27,33))<16 and abs(pose['h']-64)<10 and 'fire2' not in seen:
                seen.add('fire2' if 'fire' in seen else 'fire')
                io.mark('frem4',f)
                after=io.pulse('step',.486,.54,-.84)+.31
                limit=after+.77
                prev=None
                continue
            if s==7 and dist(pose['p'],(41,41))<14 and abs(pose['h']-145)<13 and 'aaben' not in seen:
                seen.add('aaben')
                after=io.pulse('step',.46,.86,-.52)+.34
                prev=None
                limit=after+.5
                continue
            if s==7 and dist(pose['p'],(35,72))<16 and abs(pose['h']-162)<10 and 'sving6b' not in seen:
                seen.add('sving6b')
                after=io.pulse('camera',.147,.807,0)+.34
                prev=None
                limit=after+.6
                continue
            if s==7 and dist(pose['p'],(51,72))<23 and abs(pose['h']-151)<13 and 'sving6' not in seen:
                seen.add('sving6')
                after=io.pulse('camera',.183,.91,0)+.33
                prev=None
                limit=after+.5
                continue
            if s==7 and dist(pose['p'],(100,60))<31 and abs(pose['h']-131)<13 and 'sving6' not in seen:
                seen.add('sving6')
                after=io.pulse('camera',.217 if pose['h']>135 else .237,.936,0)+.33
                prev=None
                limit=after+.5
                continue
            if s==7 and dist(pose['p'],(-16,77))<15 and abs(delta(pose['h'],-162))<12 and 'tilvenstre' not in seen:
                seen.add('tilvenstre')
                after=io.pulse('camera',.112,-.743,0)+.33
                prev=None
                limit=after+.5
                continue
            if s==7 and dist(pose['p'],(4,76))<7 and abs(delta(pose['h'],-174))<10 and 'ud' not in seen:
                seen.add('ud')
                after=io.pulse('step',.46,-.59,-.84)+.34
                prev=None
                limit=after+.5
                continue
            if s==7 and dist(pose['p'],(17,72))<20 and abs(delta(pose['h'],-172.5))<13 and 'ind7' not in seen:
                seen.add('ind7')
                io.mark('skraa7',f)
                t=io.leg('ind7')-io.legs[s].seconds+io.legs['ind7'].seconds
                limit=io.now()+1.3
                after=io.now()+.20
                prev=None
                continue
            cmd=g.refs.approach(s,prev,pose,f) if s in (1,2,4,5,7) else None
            if cmd and cmd not in seen and len(seen)<2:
                inspect(g,'naer',f)
                seen.add(cmd)
                after=io.pulse(*cmd)+(.21 if cmd[0]=='l1' else .38)
                limit=after+1.6
                prev=None
                continue
        prev=pose
        after=io.last+.045
    inspect(g,'stop',f)
    raise Lost(f'Ubekræftet ankomst {s:02}')
from .felt import cards,sun
from .hjul import spin,switch,gauge
def first(g,f):
    io=g.io
    task=[(65,9),(43,36),(64,63),(12,61)]
    progress=io.now()
    last=-1
    moves=0
    prev=None
    awaiting=None
    deadline = progress + 30
    wheel_done = False
    while io.now() < deadline and io.now()-progress<2.8:
        marks=clusters(f)
        loc=world(f,marks)
        if not (safe_hud(f) and loc and marks and not path_point(f)):
            if closed(f):return None
            f=io.frame(io.last+.024)
            continue
        h,real=loc
        near=sorted(p for p in marks if 29<=p[1]<=70)
        far=[p for p in marks if 71<=p[1]<=108]
        match={k:p for k,p in zip([3,1,0],near)}
        if far:match[2]=far[0]
        if not -16<h<89 or not match or len(match)!=len(marks) or (not far and len(near)>1):
            f=io.frame(io.last+.03)
            continue
        i=min(match)
        if awaiting is not None:
            if awaiting in match and io.last-last<.64:
                f=io.frame(io.last+.025)
                continue
            if awaiting not in match:
                moves=0
                prev=None
                progress=io.now()
            awaiting=None
        opts=cards(f)
        if i!=2 and not opts:opts=board(f)
        io.log('felt',1,i,real,opts)
        if i==2:
            if wheel_done:
                raise Lost('Hjulet er stadig synligt')
            wheel_done = True
            inspect(g,'hjul',f)
            f=spin(g,f)
            moves=0
            prev=None
            last=-1
            progress=io.now()
            continue
        x,y=match[i]
        est=640+(x-9)*10.15
        good=[v for v in opts if abs(est-v[1])<141]
        if not good:good=sun(f,est,141)
        if good:
            score,a,b=min(good,key=lambda v:abs(est-v[1]))
            dx,dy=a-640,b-360
        elif abs(x-9)>24 and moves<=1:
            dx,dy=float(np.clip(est-640,-470,470)),0
        else:
            f=io.frame(io.last+.039)
            continue
        io.mark('felt1',f)
        if good and abs(dx)<=8 and abs(dy)<=10:
            if io.last-last<.41:
                f=io.frame(io.last+.044)
                continue
            last=io.now()
            io.pulse('r2',.065)
            io.log('tryk',1,i,dx,dy)
            awaiting=i
            f=io.frame(last+.227)
        elif moves<6:
            cmd=camera(1,dx,dy,damp=bool(prev and dx*prev[0]+dy*prev[1]<0 and abs(dx)<58 and abs(dy)<42))
            moves+=1
            prev=(dx,dy)
            f=io.frame(io.pulse(*cmd)+.181)
        else:break
    inspect(g,'stop',f)
    raise Lost('Kontrol af felter ved 01')
from .felt import board,delvis
def arcade(g,f):
    io,s=g.io,g.site
    direction=-1 if s==4 else 1
    progress=io.now()
    last=-9
    pending=0
    count=0
    tries=moves=0
    prev=None
    anchor=None
    offset5=None
    forbi4=False
    deadline = progress + 20
    while io.now() < deadline and io.now()-progress<(1.69 if s==7 and count==1 else 2.67):
        marks=clusters(f)
        loc=world(f,marks)
        if not (safe_hud(f) and loc and marks and not path_point(f)):
            if pending==1 and closed(f):return anchor
            f=io.frame(io.last+.018)
            continue
        h,real=loc
        if s==3 and pending==1 and (len(marks)>1 or abs(marks[0][0]-9)>75 or marks[0][1]>89):return anchor
        if s in (2,5) and pending==1 and len(marks)==1 and (marks[0][0]>115 or marks[0][1]>75):return anchor
        if not count:
            if not ((s==2 and len(marks)<=4 and -70<h<27 and all(-80<x<38 and 12<y<94 for x,y in real)) or (s==7 and len(marks)<=5 and (94<h or h<-139) and all(15<y<94 for x,y in marks)) or (s==5 and len(marks)<=4 and 11<h<115 and all(18<y<88 for x,y in marks)) or (s==4 and len(marks)<=5 and -26<h<80 and all(22<y<88 for x,y in marks)) or (s==3 and len(marks)==1 and 66<h<121 and 37<marks[0][1]<77)):
                f=io.frame(io.last+.029)
                continue
            count=len(marks)
        if pending:
            if 0<len(marks)<pending:
                pending=0
                tries=moves=0
                prev=None
                count=len(marks)
                progress=io.now()
            elif io.last-last<(.96 if s==7 else .64) or len(marks)!=pending:
                f=io.frame(io.last+.029)
                continue
            else:
                pending=0
        if len(marks)!=count:
            f=io.frame(io.last+.025)
            continue
        i=0 if direction>0 else -1
        x,y=marks[i]
        est=640+(x-9)*8.55
        options=board(f)
        if not options or min(abs(a-est) for _,a,b in options)>78:
            options=sorted(options+[v for v in cards(f) if v[0]>.595 and not any(abs(v[1]-a)<10 for _,a,b in options)],key=lambda p:p[1])
        if not any(abs(v[1]-est)<93 for v in options) and abs(est-640)<350:
            options+=sun(f,est,95)
            options.sort(key=lambda t:t[1])
        if s==5 and count==3 and abs(marks[0][0]-marks[1][0])<17 and options:
            nearby=[v for v in options if min(abs(v[1]-640-(x0-9)*8.55) for x0,y0 in marks[:2])<124]
            if nearby:
                best=max(nearby,key=lambda p:p[0]-.001*abs(p[1]-640)+.002*(p[2]-360))
        if s==7 and options:
            for a,b in cues(f):
                if not (120<b<325 and 85<a<1195 and abs(a-est)<60):continue
                if any(abs(u-a)<30 for _,u,v in options):continue
                adj=[(u,v) for score,u,v in options if score>.66 and 72<abs(u-a)<177 and 75<v-b<154]
                if adj:
                    u,v=min(adj,key=lambda p:abs(p[0]-a))
                    if not (count==5 and a<u):
                        options.append((.59,a,v))
            options.sort(key=lambda t:t[1])
        cand=[v for v in options if abs(v[1]-est)<83]
        if len(options)==count and abs(options[i][1]-est)<167:best=options[i]
        else:best=min(cand,key=lambda v:abs(v[1]-est)) if cand else None
        io.log('skive',s,marks,h,round(est),options,best)
        if not any(abs(v[1]-est)<93 for v in options) and abs(est-640)<350:
            options+=sun(f,est,95)
            options.sort(key=lambda t:t[1])
        if s==5 and count==3 and abs(marks[0][0]-marks[1][0])<17 and options:
            nearby=[v for v in options if min(abs(v[1]-640-(x0-9)*8.55) for x0,y0 in marks[:2])<124]
            if nearby:
                best=max(nearby,key=lambda p:p[0]-.001*abs(p[1]-640)+.002*(p[2]-360))
        if s==7 and options:
            nearby=[v for v in options if abs(v[1]-est)<184]
            if nearby and abs(est-640)<160 and (len(options)==count or abs(nearby[0][1]-640)<60):
                best=nearby[0]
        if s==4 and count>1 and (moves or last>0) and options:
            nearby=[v for v in options if abs(v[1]-est)<160 and abs(v[1]-640)<=91]
            if nearby and abs(est-640)<155:
                best=min(nearby,key=lambda p:abs(p[1]-640))
        if s==4 and not forbi4 and count==5 and not best and 6<h<24 and dist(marks[-1],(13,49))<9 and dist(marks[0],(-49,52))<11:
            q=io.frame(io.last+.038)
            m=clusters(q)
            if safe_hud(q) and north(q) and abs(-angle(north(q))-h)<2 and len(m)==5 and all(dist(u,v)<4 for u,v in zip(marks,m)):
                forbi4=True
                io.mark('toende4',q)
                io.button('l2',False)
                io.pulse('step',.455,-.99,.105)
                f=io.frame(io.now()+.30)
                inspect(g,'venstre',f)
                if not(safe_hud(f) and north(f) and len(clusters(f))==5):raise Lost('Ved tønden 04')
                io.button('l2',True)
                f=io.frame(io.now()+.329)
                moves=0
                prev=None
                progress=io.now()
                continue
        if s==5 and count==2 and 54<=y<=62:
            # Bageste felt ved 05. Markeringen forbliver synlig i animationen.
            arrows=[(u,v) for u,v in cues(f) if 147<v<321 and 410<u<834 and abs(u-est)<87]
            if len(arrows)==1:
                u,v=arrows[0]
                if best and abs(best[1]-u)<8 and 104<=best[2]-v<=125:
                    offset5=best[2]-v
                if not best and abs(u-640)<145 and io.last-last>.38:
                    best=(.64,u,v+(offset5 or round(6680/y)))
                    io.log('bageste5',marks,best,offset5)
        if s==7 and count==1 and not best:
            best=delvis(f,marks)
            if best:io.log('delvist7',marks,best)
        if s==5 and options and abs(est-640)<175:
            # Kortets store spring er ofte forsinket et par billeder.
            aligned=[p for p in options if abs(p[1]-640)<78 and abs(p[2]-360)<61]
            if aligned and (count!=3 or len(aligned)==1):best=min(aligned,key=lambda p:abs(p[1]-640))
        if best:
            _,a,b=best
            dx,dy=a-640,b-360
        elif abs(est-640)>46 and moves<=2:
            dx,dy=float(np.clip(est-640,-476,476)),0
        else:
            f=io.frame(io.last+.04)
            continue
        if best and abs(dx)<=(6 if s in (2,3) else 8) and abs(dy)<=(6 if s==2 else 9):
            if io.last-last<.46:
                f=io.frame(io.last+.026)
                continue
            if tries>=2:break
            io.mark('bonus'+str(s),f)
            if count==1:anchor=real[0]
            last=io.now()
            io.pulse('r2',.065)
            io.log('tryk',s,count,dx,dy)
            progress=io.now()
            pending=count
            tries+=1
            near=[p for p in options if 37<(p[1]-a)*direction<(357 if s==5 else 277)]
            if count>1 and near and abs(near[0 if direction>0 else -1][1]-640-(marks[i+direction][0]-9)*8.55)<(141 if s in (5,7) else 90):
                _,u,v=near[0 if direction>0 else -1]
                gap=u-a
                if s==2:gap*=.94 if abs(gap)<141 else .974
                if s==7:gap*=1.005
                if s==5 and abs(gap)>240:gap*=.985
                cmd=camera(s,gap,v-b,adjoining=True)
                io.sleep(.053)
                f=io.frame(io.pulse(*cmd)+(.226 if s in (4,5,7) else .18))
            elif s==7 and count>1 and 12<marks[1][0]-x<22:
                io.sleep(.06)
                f=io.frame(io.pulse(*camera(7,119,0))+.178)
            else:f=io.frame(last+(.191 if count==1 else .27))
        elif moves<6:
            io.mark('ret'+str(s),f)
            if s in (2,4,5) and not moves and .20<io.last-last<.38 and best:
                dy-={2:34,4:34,5:42}[s]
                if abs(dx)<7 and abs(dy)<8:
                    f=io.frame(last+.432)
                    continue
            if s==2 and last<0 and not moves and abs(dx)<90:dx*=1.24
            if s==5 and count==2 and .38<io.last-last<1.78 and abs(dx)<9 and abs(dy)<=14:
                if abs(dy)>9:dy*=1.24
            if s==7 and abs(dy)<=8:dy=0
            if s==7 and 9<=abs(dx)<=38:dx*=1.28
            if s==7 and abs(dx)>330:dx*=1.17
            cmd=camera(s,dx,dy,damp=bool(prev and dx*prev[0]+dy*prev[1]<0 and abs(dx)<58 and abs(dy)<42))
            moves+=1
            prev=(dx,dy)
            f=io.frame(io.pulse(*cmd)+.18)
        else:break
    inspect(g,'stop',f)
    raise Lost(f'Kontrol af felter ved {s:02}')
def station(g):
    io,s=g.io,g.site
    g.phase('post')
    if s==3:
        a=io.frame(io.now()+.04)
        b=io.frame(io.last+.05)
        if all(safe_hud(v) and north(v) and 66<-angle(north(v))<82 and len(clusters(v))==1 and dist(clusters(v)[0],(22,80))<9 for v in (a,b)):
            io.mark('vaeg3',b)
            io.leg('vaeg3')
            a=io.frame(io.now()+.28)
            b=io.frame(io.last+.05)
            inspect(g,'trinvaeg',b)
        if all(safe_hud(v) and north(v) and 65<-angle(north(v))<77 and len(clusters(v))==1 and dist(clusters(v)[0],(60,88))<10 for v in (a,b)):
            io.mark('bord3',b)
            io.leg('bred3')
            a=io.frame(io.now()+.28)
            b=io.frame(io.last+.05)
            inspect(g,'trinbred',b)
        if all(safe_hud(v) and north(v) and 67<-angle(north(v))<78 and len(clusters(v))==1 and dist(clusters(v)[0],(45,78))<13 for v in (a,b)):
            io.mark('skraa3',b)
            io.leg('ind3')
            f=io.frame(io.now()+.224)
            inspect(g,'trin',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 03')
        a=io.frame()
        b=io.frame(io.last+.055)
        if all(safe_hud(v) and north(v) and 66<-angle(north(v))<83 and len(clusters(v))==1 and dist(clusters(v)[0],(52,67))<18 for v in (a,b)):
            io.mark('skraa3b',b)
            io.leg('ind3b')
            f=io.frame(io.now()+.224)
            inspect(g,'trinb',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 03b')
    if s==4:
        a=io.frame()
        b=io.frame(io.last+.046)
        if all(safe_hud(v) and north(v) and len(clusters(v))==1 and dist(clusters(v)[0],(9,58))<6 and abs(-angle(north(v)))<6 for v in (a,b)):
            io.mark('sidste4',b)
            io.pulse('step',.366,.969,-.19)
            f=io.frame(io.now()+.29)
            inspect(g,'trin4b',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 04b')
        if all(safe_hud(v) and north(v) and len(clusters(v))==2 and dist(clusters(v)[0],(-5,56))<6 and abs(-angle(north(v))-22)<5 for v in (a,b)):
            io.mark('skift4',b)
            io.pulse('step',.474,.90,-.405)
            f=io.frame(io.now()+.34)
            inspect(g,'trin4',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 04')
        if (len(clusters(b))>=4 and clusters(b)[-1][0]<-24) or (not north(b) and clusters(b)):
            a=io.frame(io.last+.076)
            b=io.frame(io.last+.05)
            if all(safe_hud(v) and len(clusters(v))>=4 and clusters(v)[-1][0]<-36 and 27<=clusters(v)[-1][1]<=59 and clusters(v)[0][0]<-96 for v in (a,b)):
                io.mark('tidligt4',b)
                io.pulse('camera',.243,-.925,0)
                f=io.frame(io.now()+.28)
                inspect(g,'rettet4',f)
                if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 04c')
    if s==7:
        a=io.frame()
        b=io.frame(io.last+.046)
        if all(safe_hud(v) and north(v) and len(clusters(v))==5 and dist(clusters(v)[0],(7,59))<9 and abs(delta(-angle(north(v)),104))<10 for v in (a,b)):
            io.mark('yderst7',b)
            io.pulse('step',.487,-.99,-.12)
            b=io.frame(io.now()+.31)
            inspect(g,'trin7f',b)
            if not (safe_hud(b) and clusters(b)):raise Lost('Indgang 07f')
        if not clusters(b):
            a=io.frame(io.last+.055);b=io.frame(io.last+.039)
        if all(safe_hud(v) and north(v) and len(clusters(v))==5 and clusters(v)[0][0]<-49 and 115<-angle(north(v))<160 for v in (a,b)):
            io.mark('yderstvenstre7',b)
            io.pulse('step',.412,-.989,-.066)
            f=io.frame(io.now()+.31)
            inspect(g,'trin7g',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 07g')
        if all(safe_hud(v) and north(v) and len(clusters(v))==5 and dist(clusters(v)[0],(-13,60))<9 and abs(delta(-angle(north(v)),148))<9 for v in (a,b)):
            io.mark('hjoerne7',b)
            io.pulse('step',.319,.96,-.24)
            f=io.frame(io.now()+.30)
            inspect(g,'trin7e',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 07e')
        if all(safe_hud(v) and north(v) and len(clusters(v))==5 and dist(clusters(v)[0],(13,57))<15 and abs(delta(-angle(north(v)),129))<13 for v in (a,b)):
            io.mark('hoejre7',b)
            io.pulse('step',.453,.94,-.32)
            f=io.frame(io.now()+.34)
            inspect(g,'trin7d',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 07d')
        if all(safe_hud(v) and north(v) and len(clusters(v))==2 and dist(clusters(v)[0],(9,49))<10 and abs(delta(-angle(north(v)),141))<9 for v in (a,b)):
            io.mark('venstre7b',b)
            io.pulse('step',.49,-.94,.39)
            f=io.frame(io.now()+.34)
            inspect(g,'trin7c',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 07c')
        if all(safe_hud(v) and north(v) and len(clusters(v))==1 and dist(clusters(v)[0],(9,65))<9 and abs(delta(-angle(north(v)),161))<13 for v in (a,b)):
            io.mark('venstre7',b)
            io.pulse('step',.328,-.945,-.24)
            f=io.frame(io.now()+.34)
            inspect(g,'trin7b',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 07b')
        if all(safe_hud(v) and north(v) and len(clusters(v))==5 and dist(clusters(v)[0],(-50,55))<10 and abs(delta(-angle(north(v)),178))<6 for v in (a,b)):
            io.mark('skift7',b)
            io.leg('ind7b')
            f=io.frame(io.now()+.28)
            inspect(g,'trin7',f)
            if not (safe_hud(f) and clusters(f)):raise Lost('Indgang 07')
    io.button('l2',True)
    try:
        f=io.frame(io.now()+.33)
        inspect(g,'udsyn',f)
        if s==1:return first(g,f)
        if s == 7 and not (safe_hud(f) and north(f) and clusters(f)):
            raise Lost('Udsynet ved 07 er ændret')
        if s==7 and gauge(f) and gauge(f)>=28:
            switch(io)
            io.log('ekstra_fokus',gauge(f))
            f=io.frame(io.now()+.185)
        if s in (2,3,4,5,7):return arcade(g,f)
        f=io.frame(io.last+.23)
        inspect(g,'post',f)
        raise Lost(f'Billedkontrol ved ny post {s:02}')
    finally:io.button('l2',False)


def to3(g):
    io=g.io
    after=io.now()+.002
    until=io.now()+3.8
    prev=None
    steps=0
    while io.now()<until:
        f=io.frame(after)
        after=io.last+.019
        m=clusters(f)
        n=north(f)
        if not (safe_hud(f) and n and len(m)==1 and not path_point(f) and (m[0][0]>119 or m[0][1]>70)):
            prev=None
            continue
        h=-angle(n)
        if not prev or abs(delta(h,prev[0]))>1.8 or dist(m[0],prev[1])>4:
            prev=(h,m[0])
            continue
        io.log('til03',prev,h,m)
        io.mark('ny03',f)
        if 66<h<76 and 24<m[0][0]<81 and 74<m[0][1]<109:
            if 24<m[0][0]<48:io.legs[3]=io.legs['kort3']
            g.stations.append(2)
            return
        err=delta(71,h)
        if steps>2 or abs(err)>103 or abs(err)<3:break
        axis=np.sign(err)*np.interp(abs(err),[3,10,20,45,57,68,76,88,102],[24,56,99,246,326,405,475,575,687])
        x,y,t=stick(axis*(1.80 if abs(err)>45 else 1.24),0,2.50)
        after=io.pulse('camera',t,x,y)+.236
        prev=None
        steps+=1
    raise Lost('Udgangspunkt til 03')


def leave(g,anchor=None):
    io,s=g.io,g.site
    g.phase('afgang')
    if s==2:return to3(g)
    limit=io.now()+1.13
    a=None
    moves=0
    after=io.now()+.002
    while io.now()<limit:
        f=io.frame(after)
        b=closed(f)
        after=io.last+.014
        if not same(a,b):
            a=b
            continue
        if s==3:
            io.mark('ny04',f)
            io.log('to4',a,b)
            if not moves and 74<b['h']<102 and -141<b['p'][0]<-91 and 33<b['p'][1]<87:
                after=io.pulse('camera',.341+.004*(b['h']-87.5),-.943,0)+.289
                limit=after+.99
                moves=1
                a=None
                continue
            if 60<=b['h']<68 and dist(b['p'],(-29,76))<16 and moves==1:
                io.legs[4]=io.legs['dyb4']
                g.stations.append(3)
                return
            if 48<b['h']<62 and dist(b['p'],(2,80))<27 and moves==1:
                io.legs[4]=io.legs['sving4']
                g.stations.append(3)
                return
            if 42<b['h']<69 and dist(b['p'],(2,80))<45 and moves<2:
                after=io.pulse('camera',.335+.005*(b['h']-53.2),-.95,0)+.38
                limit=after+.99
                moves=2
                a=None
                continue
            if -44<b['h']<-19 and dist(b['p'],(139,53))<26:
                g.stations.append(3)
                return
            raise Lost('Måling af åbning til 04')
        if s==5:
            io.mark('til07',f)
            io.log('til07',a,b)
            if abs(b['h']-77.82)<=5 and dist(b['p'],(139,-35))<=12:
                g.stations.append(5)
                return
            raise Lost('Måling af næste markør')
        cmd=g.refs.exit(s,a,b,anchor)
        if s==7 and cmd[0]=='wait' and b['edge'] and 131<=b['p'][0]<=139 and 61<=b['p'][1]<=71 and abs(delta(b['h'],-175))<7 and moves:
            a=b
            continue
        if s==7 and b['p'][0]>=135 and 59<=b['p'][1]<=73 and abs(delta(b['h'],-175))<8:
            cmd=('step',.489,.901,.512)
        if s==7 and 122<=b['p'][0]<135 and 65<b['p'][1]<79 and abs(delta(b['h'],-175))<7:
            io.legs[8]=io.legs['ud7']
            cmd=('ready',)
        if s==1 and cmd[0]=='turn' and 11<cmd[1]<20:cmd=('turn',22.4 if b['h']<-1.8 else 19.)
        if s==4 and cmd[0] in ('ready','step'):
            v=variant(a,b)
            if (not v or b['p'][0]>=106) and 97<=b['p'][0]<=125 and -32<=b['p'][1]<-11 and -4<b['h']<9:v='lang-bue'
            if not v:raise Lost('Ukendt bue ved 04')
            io.legs[5]=io.legs[v]
            cmd=('ready',)
        io.log('gate',s,a,b,anchor,cmd)
        io.mark('afgang'+str(s),f)
        if cmd[0]=='ready':
            g.stations.append(s)
            return
        if moves>=3 or cmd[0] not in ('turn','step'):break
        moves+=1
        if cmd[0]=='turn':
            err=cmd[1]
            axis=err*(4.5 if abs(err)<23 else 7.6)
            if s==2 and 48<=abs(err)<=64:axis=float(np.copysign(326,err))
            if s==7 and abs(err)<33:axis=err*3.36
            x,y,t=stick(float(np.clip(axis,-697,697))*(1.15 if s==4 and abs(err)>30 else 1.065),0,2.50)
            cmd=('camera',t,x,y)
        after=io.pulse(*cmd)+(.33 if cmd[0]=='step' else .241)
        limit=after+1.
        a=None
    raise Lost(f'Afgang {s:02} ikke bekræftet')


def play(g):
    io=g.io
    for s in SITES:
        g.site=s
        g.phase('løb')
        if s not in io.legs:
            raise Lost(f'Nyt stræk til {s:02}')
        t=io.leg(s)
        approach(g,t)
        for visit in range(2):
            try:
                anchor=station(g)
                break
            except Lost as err:
                if not (visit==0 and s in (4,7) and 'Kontrol af felter' in str(err)):raise
                f=io.frame(io.now()+.29)
                m=clusters(f)
                if not(safe_hud(f) and north(f) and m):raise
                if s==7 and len(m)==1 and -12<m[0][0]<27 and 42<m[0][1]<76:
                    io.mark('sidste7',f)
                    io.pulse('step',.381,-.978,-.11)
                    f=io.frame(io.now()+.31)
                    if not(safe_hud(f) and north(f) and clusters(f)):raise
                elif len(m)>2 and s!=7:raise
                inspect(g,'nytudsyn',f)
        leave(g,anchor)
    if g.stations[-1:]!=[7]:raise Lost('Næste stræk kræver kontrol')
    g.site=8
    g.phase('END')
    io.leg(8)
    g.after_line=True
