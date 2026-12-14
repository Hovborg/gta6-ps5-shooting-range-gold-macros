from ui import *
import json
from lokale_filer import guard
from time import strftime
class Session:
    saw_start = False

    def __init__(self,mode):
        self.dir=RUNS/(strftime('%Y%m%d-%H%M%S')+'_'+mode)
        t=ms()
        if mode.startswith(("cops", "hunt")):
            self.s = Arcade()
        elif mode == "saloonLive":
            self.s = SaloonBeginner()
        elif mode == "saloonIntermediate":
            self.s = SaloonIntermediate()
        elif mode == "saloonMaster":
            self.s = SaloonMaster()
        elif mode in ("fruit", "adv", "master", "zombiePlay", "gPointPlay"):
            self.s = None
        else:
            self.s = Saloon()
        self.cache_ms=ms()-t
        self.events=[]
        self.pics={}
        self.start=ms()
        self.go_at=None
        self.did=False
        self.last=None
        self.adjusts=0
        self.confirmed=False
        self.prepare_view=None
    def guard(self):
        guard()
    def snap(self,tag='',hold=False):
        self.guard()
        f=capture(self.p)
        d=self.s.inspect(f)
        d.update(f.timing())
        d['relative_ms']=round(f.received-self.start,2)
        d['go']=self.s.go(f)
        d['name']=tag
        d['same_pixels']=f.key==self.last
        self.last=f.key
        self.events.append(d)
        if hold:self.pics[tag]=f
        return f,d
    def start_game(self):
        if self.p.playing():raise RuntimeError('busy')
        f,d=self.snap('before',True)
        s=self.s
        if not s.paused_restart(f) and not s.restart(f) and not s.complete(f):
            if (similar(f.gray,(556,72,723,100),s.r['restart_screen'])>.87 and
                (similar(f.gray,(560,110,720,151),s.r['restart_screen'])>.8 or
                (s.finish is not None and similar(f.gray,(539,106,741,155),s.finish)>.9))):
                self.p.tap('up',.062)
                sleep(.53)
                f,d=self.snap('awaken',True)
        if not (s.restart(f) or s.paused_restart(f) or s.complete(f)):
            print('not ready',d,flush=True)
            return False
        self.did=True
        self.start=ms()
        for obs in self.events:
            obs['relative_ms']=round(obs['host_ms']-obs['conversion_ms']-self.start,2)
        self.p.tap('cross',.08)
        wait_ms(self.start+2800)
        i=0
        prepared=False
        next_check=0
        panel_start=None
        while ms()-self.start<11800:
            f,d=self.snap('count'+str(i))
            if i%16==0:self.pics[d['name']]=f
            if d['panel'] and panel_start is None:panel_start=f.received
            if self.prepare_view and not prepared and not d['go'] and d['scene'] and ms()>next_check and f.received-panel_start<2370:
                prepared=self.prepare_view(self,f,d)
                next_check=ms()+96
            if d['go'] and d['scene'] and not d['same_pixels']:
                self.pics['go']=f
                self.go_at=f.received
                print('GO',round(self.go_at-self.start),d['margin'],flush=True)
                return True
            if d['go'] and 'go_unknown' not in self.pics:self.pics['go_unknown']=f
            i+=1
            wait_ms(f.begin+25)
        print('no GO',flush=True)
        return False
    def end_game(self):
        if self.did:self.p.release_all()
        sleep(.2)
        f,d=self.snap('end',True)
        if self.did and d['panel'] and (self.go_at or any(e['panel'] and e.get('go') for e in self.events)):
            self.p.tap('options',.08)
            sleep(.84)
            f,_=self.snap('menu',True)
            if self.s.paused(f) and not self.s.paused_restart(f):
                self.p.tap('right',.08)
                sleep(.42)
                f,_=self.snap('restart',True)
            print('restart selected',self.s.paused_restart(f),flush=True)
    def save(self):
        Session.saw_start = 'go' in self.pics
        self.dir.mkdir(parents=True, exist_ok=False)
        d=dict(events=self.events,cache_ms=self.cache_ms,go_at=self.go_at,started=self.start)
        (self.dir/'status.json').write_text(json.dumps(d,indent=1))
        for n,f in self.pics.items():
            cv.imwrite(str(self.dir/(n+'.png')),f.bgr,[cv.IMWRITE_PNG_COMPRESSION,1])
        print('saved',self.dir.name,len(self.events),'frames',len(self.pics),flush=True)
    def run(self,work):
        try:
            with viewer() as p:
                self.p=p
                try:
                    if self.start_game():work(self)
                except KeyboardInterrupt:
                    if self.did:p.release_all()
                    print('stopped')
                    return
                except BaseException:
                    if self.did:p.release_all()
                    raise
                else:self.end_game()
        finally:self.save()
def observe(c):
    for i in range(20):
        wait_ms(c.go_at+80*(i+1))
        f,d=c.snap('new'+str(i),i in (2,7,10,16))
    cont=[e for e in c.events if e['name'].startswith('new')]
    print('observed',len(cont),sum(e['scene'] for e in cont),np.percentile([e['analysis_ms'] for e in cont],[50,95]),flush=True)
if __name__=='__main__':Session('observe').run(observe)
