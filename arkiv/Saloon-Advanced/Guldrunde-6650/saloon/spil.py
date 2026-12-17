"""One attempt from SALOON - ADVANCED COMPLETE with Restart available."""
import math

from .camera import FACADE, drej_til, rem
from .gl import Spil, now
from .revolver import REVOLVER, START_L2, UR
from .runde import LostView, Runde, SPOR, STED
from .screens import References
from .sigte import Sigte


class Finished(Exception):
    """The result replaced the playing field during a measurement."""


class Attempt(Spil):
    armed = False

    def billede(self, efter=0.):
        f = super().billede(efter)
        if self.armed and self.refs.menu(f):
            raise Finished
        return f


def start(s):
    M, SI = s.refs.model, s.refs.view
    if s.vent(s.refs.menu, 1.5) is None:
        raise RuntimeError("Expected SALOON - ADVANCED COMPLETE with Restart")
    s.stick("right", .5, 0)
    s.sov(.1)
    s.stick("right", 0, 0)
    s.sov(1.1)
    for _ in range(8):
        h = s.refs.heading(s.billede(now()))
        if h is not None:
            break
        s.stick("right", 1, 0)
        s.sov(.12)
        s.stick("right", 0, 0)
        s.sov(.35)
    if h is None:
        raise RuntimeError("Minimap N not found")
    if abs(rem(FACADE - h)) > 4:
        drej_til(s, FACADE)
        s.sov(.3)
    if not s.refs.menu(s.billede(now())):
        raise RuntimeError("Restart is no longer visible")
    s.tryk("cross")
    t0 = now()
    s.sov(START_L2)
    if s.refs.menu(s.billede(now())):
        raise RuntimeError("Restart did not leave the results screen")
    s.ned("l2")
    s.sov(.9)
    q = Runde(s, Sigte(s, REVOLVER), M, SI)
    q.t0 = t0
    q.e0, q.s0 = now() - t0 - 6.4, now()
    for _ in range(16):
        f = s.billede(now())
        v, n = SI.vinkel(f, M)
        if v is not None:
            q.vs, q.vb, q.ok = list(v), v, True
            q.last_seen = now()
            s.armed = True
            return q
        h = s.refs.heading(f)
        if h is not None and abs(rem(FACADE - h)) > 8:
            s.op("l2")
            s.sov(.35)
            drej_til(s, FACADE)
            s.sov(.15)
            s.ned("l2")
            s.sov(.8)
        else:
            s.sov(.12)
    raise RuntimeError("Cannot locate the facade. Check camera and reference images.")


def husk_tomme(q):
    """Foer uret starter: se alle faste pladser tomme. Slut ved T0."""
    for p in ((700, 325), (655, 185), (560, 300), (370, 285)):
        if q.e() > .9:
            q.s.log("ingen tid til tomme pladser")
            break
        q.flyt(q.M.sigt_paa(p, q.vs))
        f = q.se()
        if q.ok:
            n = []
            for nr in STED:
                r = q.PL.se(f, q.vb, nr)
                if r and r[0] < .56 and r[0] < r[1] + .04 and (nr not in ("T0", "T1") or q.e() < .3) and q.PL.husk(f, q.vb, nr):
                    q.sidst_tom[nr] = q.s.t
                    n.append(nr)
            q.s.log("tomme", p, n, "e", round(q.e(), 2))


def runde(q, slut):
    s, M = q.s, q.M
    vent_paa, tom = None, now()
    while now() < slut:
        e = q.e()
        if e > 60.2:
            break
        f = q.se()
        if not q.ok:
            continue
        if q.uklar:
            q.dom()
        for nr in list(q.emner):
            if q.nede(q.emner[nr].sp):
                q.gjort[nr] = now()
        # Aim during the countdown. Wait for a running clock before engaging.
        if q.startet is None and now() - q.t0 > 10:
            raise RuntimeError("No readable running clock")
        L = q.levende(f) if q.startet is not None else []
        if not L:
            if q.fokus_fra:
                q.fokus(False)
            naest = next((sp for sp in SPOR if sp.nr not in q.gjort and e < sp.e + sp.varer + .6), SPOR[-1])
            if naest.nr == 18 and 17 not in q.gjort:
                naest = SPOR[17]
            graense = 1 if naest.navn == "panser" else 2 if naest.nr in (6, 7, 10, 12, 13) else 3
            if q.startet is not None and q.skud >= graense and now() > q.klar and now() - tom > .05:
                q.lad()
            dx, dy = naest.krop[0]
            x = naest.x0 + (14 if naest.v > 0 else -14 if naest.v < 0 else 0)
            v = M.sigt_paa((x + dx, naest.y(x) + dy), q.vs)
            if math.hypot(*q.afstand(v)) > 7:
                q.flyt(v)
            if naest.nr != vent_paa:
                vent_paa = naest.nr
                s.log("vent paa", naest.nr, "e", round(e, 1), "skud", q.skud)
            continue

        def slutter(z):
            return q.rest(z, now()) - (4. if z.sp.nr == 4 and any(a.sp.nr == 3 and a.sted(now())[0] > 626 for a in L) else 0.)
        z = min(L, key=slutter)
        if q.tag(z, [a for a in L if a is not z]):
            q.gjort[z.sp.nr] = now()
            q.emner.pop(z.sp.nr, None)
        tom, vent_paa = now(), None


def run(client, refs):
    with Attempt(client, refs) as s:
        q = start(s)
        try:
            husk_tomme(q)
            runde(q, q.t0 + UR + 80.)
            q.dom()
        except (Finished, LostView):
            # The results overlay can replace the facade before its text appears.
            # Release aim and accept only a newly confirmed results screen.
            pass
        else:
            if q.fokus_fra:
                q.fokus(False)
        s.armed = False
        s.op("l2")
        if q.startet is None or s.vent(refs.menu, 3.0) is None:
            raise RuntimeError("No confirmed new Saloon Advanced result")
        return True
