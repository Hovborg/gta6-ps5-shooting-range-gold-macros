"""Run one Hunting Master attempt with the configured local viewer."""
import hunt_master as game
from frames import capture, ms, viewer
from hunting_sticks import Controller, Record, stick_tick, wait as sleep
from parallel_quick import ParallelQuick
from saloon_hud import chud, panel, result_pause
from ui import similar, normscore, contrast, require_hunting_master_retry


def result(f):
    for key in ('090349_huntMasterPlay/final','093038_huntMasterPlay/before',
                '093038_huntMasterPlay/final','huntMasterResultOne'):
        mat = game.art(game.pic(key))
        if (similar(f.gray,(549,72,728,100),mat)>.927 and
                normscore(contrast(f.gray[102:151,545:735]),contrast(mat[102:151,545:735]))>.85):
            return True
    ref = game.art(game.pic('huntMasterFailed'))
    def quality(area, template):
        return normscore(contrast(area), contrast(template))
    return (quality(f.gray[68:101, 515:769], ref[72:98, 551:723]) > .896
            and quality(f.gray[101:154, 521:753], ref[104:150, 556:724]) > .80)


def footer(f):
    mat = game.art(game.pic('093038_huntMasterPlay/before'))
    return normscore(contrast(f.gray[642:668,1164:1258]),contrast(mat[642:668,1164:1258]))>.68


def warm():
    for i in range(len(game.artwork)):
        game.icon(i)
        game.half(i)
    for prepare in (game.daytime,game.additional_refs,game.fixed,game.log_patches,
                    game.line_templates,game.seventh_icons,game.centre_rows,game.late_rows):
        prepare()


def run():
    game.zoom_tick = game.shift = stick_tick
    warm()
    c = Record()
    c.ranked = True
    c.read_panel = panel
    with viewer() as live, ParallelQuick() as matcher:
        if live.playing():
            raise RuntimeError('busy')
        p = Controller(live, c)
        first = capture(p)
        sleep(.16)
        if first.key == capture(p).key:
            raise RuntimeError('No fresh frame')
        c.matcher=matcher
        def snap(tag):
            c.guard()
            f=capture(p)
            h=panel(f.bgr)
            c.pics[tag]=f
            c.events.append((tag,h.score,h.multiplier,h.time_ms,round(f.received-c.start)))
            if not tag.startswith('win') or int(tag[3:])%3==0:
                print(tag,h.score,h.multiplier,h.time_ms,flush=True)
            return f,h

        started=False
        try:
            f,h=snap('before')
            require_hunting_master_retry(f)
            c.guard()
            p.tap('cross',.08)
            started=True
            c.start=ms()
            sleep(3.12)
            prev=None
            held=None
            prepared=0
            for i in range(225):
                c.guard()
                f=capture(p)
                h=chud(f.bgr)
                if i%29==0:c.pics['wait'+str(i)]=f
                t=h.time_ms
                if t==prev==60000 and h.score==0 and c.s.hud(f):
                    if not held:
                        c.guard()
                        p.press('l2')
                        held=ms()
                        sleep(.56)
                        continue
                    if prepared<2 and ms()-held<2020:
                        c.pics['preview' if not prepared else 'adjusted']=f
                        prepared+=1
                        q,z,w=game.opening_align(f.gray)
                        if q>=.87 and ms()-held<2360 and -184<z<423 and -100<w<112:
                            if abs(z-176)>7 or abs(w+31)>6:
                                game.zoom_tick(p,c,z-176,w+31)
                        continue
                if t and prev and 0<prev-t<300 and 54000<t<60000 and h.score==0 and c.s.hud(f):
                    c.pics['go']=f
                    if not held:
                        p.press('l2')
                        sleep(.537)
                    f,h=snap('view')
                    game.series(c,p,snap,78,10000)
                    break
                prev=t
                sleep(.021)
        finally:
            p.release_all()
            try:
                if started and not getattr(c,'frozen',False):
                    sleep(.47)
                    f,h=snap('end')
                    if c.s.hud(f) and (not h.time_ms or h.time_ms>900):
                        c.guard()
                        p.tap('options',.08)
                        sleep(.91)
                        snap('pause')
                    else:
                        for i in range(30):
                            c.guard()
                            if result(f) and footer(f):
                                c.pics['final']=f
                                p.tap('options',.08)
                                sleep(.91)
                                f,h=snap('resultPause')
                                print('paused result',result_pause(f),flush=True)
                                break
                            sleep(.155)
                            f=capture(p)
                        else:
                            c.pics['check']=f
            finally:
                p.release_all()
                c.save()
                print('last',max([e[1] or 0 for e in c.events]+[0]),flush=True)
