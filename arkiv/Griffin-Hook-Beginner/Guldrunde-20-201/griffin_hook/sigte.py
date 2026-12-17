"""Sigte: kameramodel pr. spilbillede, planlaegning af udslag og skud.

Hvert spilbillede laegger udslaget r(m) til farten, indtil
loftet v(m). Slip standser med det samme. Lodret er 2,5 gange langsommere. Et udslag ses 0,18-0,21 s
efter afsendelse, et skud 0,27 s efter. Kuglen forlader altsaa loebet ca. 2 billeder efter, at et samtidigt
kameraudslag har virket, saa R2 maa trykkes lidt foer bevaegelsen slutter, og naeste bevaegelse skal vente.
"""
import numpy as np

from .gl import P, now

_M = [.30, .40, .45, .50, .55, .60, .65, .70, .75, .80, .85, .90, .95, 1.0]


# Spillet bremser sigtet oven i en skive (maalt paa 181 udslag). Inde i feltet omkring midten
# virker kun f0 + f1 * takt af udslaget, mindst taettest paa kanten. Udenfor virker ude.
# (f0, f1, ude, halv bredde, halv hoejde, kantens bredde, fald ud mod kanten)
BREMS = (.535, .107, .86, 25.1, 27., .16, .24)
# Udslag taet paa vandret eller lodret traekkes ind paa aksen: under AKSE[0] grader helt, over AKSE[1] slet ikke.
AKSE = (9.3, 21.7)


def _mod_akse(v):
    """Vinkel fra naermeste akse, der skal sendes, for at sigtet bevaeger sig v grader fra aksen."""
    if v >= AKSE[1]:
        return v
    return 0. if v < .8 else AKSE[0] + v * (AKSE[1] - AKSE[0]) / AKSE[1]


class Vaaben:
    def __init__(self, navn, loft, trin, F, interval, rekyl, brems=None):
        self.navn, self.loft, self.trin, self.F = navn, np.array(loft, float), np.array(trin, float), F
        self.interval = interval            # mindste tid mellem skud
        self.rekyl = rekyl                  # [(tid efter tryk, dx, dy)] som billedet viser det
        self.brems = brems
        self.ro = rekyl[-3][0] if brems else 0.   # saa laenge efter et skud er billedet sikkert i ro igen
        self.lodret = 2.5                   # saa meget langsommere er sigtet op og ned
        self.akse = bool(brems)             # udslag taet paa vandret/lodret traekkes ind paa aksen
        self.sikker = 0.                    # en maaling skal vaere saa gammel efter sidste skud, foer der skydes paa den

    def v(self, m):
        return float(np.interp(m, _M, self.loft))

    def r(self, m):
        return float(np.interp(m, _M, self.trin))

    def m_for(self, v):
        """Mindste udslag, hvis loft er v."""
        return float(np.interp(v, self.loft, _M))

    def vinkel(self, dx, dy):
        """Billedpunkter fra midten -> strakt ud, saa store afstande regnes i vinkel."""
        F = self.F
        return F * np.arctan(dx / F), F * np.arctan(dy / np.hypot(F, dx))

    def virkning(self, x, y, k, felter):
        """Hvor stor en del af udslaget virker i takt k, naar sigtet staar i (x, y)? felter = skivernes midter."""
        if not self.brems:
            return 1.
        f0, f1, ude, a, b, kant, fald = self.brems
        f = ude
        for X, Y in felter:
            ex, ey = abs(x - X) / a, abs(y - Y) / b
            w = min(1., max(0., (1 + kant / 2 - max(ex, ey)) / kant))
            if w:
                f = min(f, ude + (min(ude, f0 + f1 * k - fald * min(ex, 1.)) - ude) * w)
        return f

    def plan(self, ex, ey, hurtigt=1.0, felter=(), q=1.):
        """Udslag pr. spilbillede, der flytter sigtet (ex, ey). Returnerer (liste, forventet sum).

        q > 1: spillet holder sigtet fast paa en skive, saa kun 1/q af det normale virker.
        """
        return self.plan_v(*self.vinkel(ex, ey), hurtigt, felter, q)

    def plan_v(self, ax, ay, hurtigt=1.0, felter=(), q=1.):
        """Som plan, men afstanden er strakt ud (vinkel gange F), saa store drejninger ogsaa kan planlaegges."""
        sx, sy = ax, self.lodret * ay
        S = float(np.hypot(sx, sy))
        if S < 1.2:
            return [], 0.
        ux, uy = sx / S, sy / S
        kx, ky = ux, uy
        if self.akse:
            v = float(np.degrees(np.arctan2(abs(uy), abs(ux))))
            v = _mod_akse(v) if v < 45 else 90 - _mod_akse(90 - v)
            kx, ky = float(np.copysign(np.cos(np.radians(v)), ux)), float(np.copysign(np.sin(np.radians(v)), uy))
        fart, sum_, ud = 0., 0., []
        rest = S
        while rest > .8 and len(ud) < 45:
            f = self.virkning(ux * sum_, uy * sum_ / self.lodret, len(ud), felter) / q
            top = min(fart + self.r(hurtigt), self.v(hurtigt))
            if rest >= top * f:
                m, d = hurtigt, top
            else:
                # Sidste billede: netop resten. Er resten lille, er farten under optrapningen.
                d = rest / f
                m = self.m_for(d)
                if min(fart + self.r(m), self.v(m)) < d - .5:
                    # Optrapningen raekker ikke til loftet: vaelg m efter trinnet i stedet
                    for m in np.linspace(m, 1., 24):
                        if min(fart + self.r(m), self.v(m)) >= d:
                            break
                d = min(fart + self.r(m), self.v(m))
            ud.append((m * kx, m * ky))
            fart = d
            sum_ += d * f
            rest -= d * f
            if rest < 1.5:
                break
        return ud, sum_

_loft_k = [0, 2.5, 4.0, 5.35, 7.9, 10.3, 14.6, 16.4, 24.3, 32.2, 47.5, 65, 82, 100]
_trin_k = [0, 2.5, 4.0, 5.35, 6.5, 7.2, 8.2, 8.8, 9.7, 10.3, 11.0, 12.0, 12.7, 13.4]
KIKKERT = Vaaben("kikkert", _loft_k, _trin_k, 3240., .26,
                 [(.28, 4, 5), (.31, 27, 44), (.34, 22, 36), (.37, 17, 31), (.41, 14, 23), (.45, 10, 19), (.48, 6, 8),
                  (.52, 3, 5), (.60, 0, 0)])
KIKKERT.akse = True  # Scope movement snaps to the nearest axis at small angles.
PISTOL = Vaaben("pistol", [0, 1.9, 2.9, 3.9, 5.9, 7.7, 10.9, 12.0, 18.2, 24.6, 35.5, 47, 58, 72],
                [0, 1.9, 2.9, 3.9, 5.0, 5.8, 6.9, 7.6, 8.5, 9.4, 9.9, 10.5, 11.0, 11.5], 720., .467,
                [(.26, 0, 0), (.30, 0, 33), (.34, 0, 35), (.38, 0, 28), (.40, 0, 23), (.44, 0, 14), (.47, 0, 3), (.50, 0, 0),
                 (.56, 0, 0), (.62, 0, 0)], BREMS)

# Haglgevaer: kamera som pistolen. Rekylen er maalt paa 11 skud: sigtet svinger tilbage forbi
# nul og er foerst i ro efter 0,84 s. Der skydes derfor kun efter en maaling mindst 0,64 s efter sidste skud.
HAGL = Vaaben("hagl", PISTOL.loft, PISTOL.trin, 720., .70,
              [(.21, 0, 0), (.24, 0, 21), (.28, 0, 29), (.31, 0, 34), (.34, 0, 36), (.38, 0, 32), (.41, 0, 26), (.44, 0, 18),
               (.47, 0, 8.5), (.50, 0, 3), (.53, 0, -3), (.57, 0, -7), (.60, 0, -9.5), (.64, 0, -9.5), (.68, 0, -8),
               (.72, 0, -5.5), (.76, 0, -3.5), (.80, 0, -2), (.84, 0, 0), (.90, 0, 0), (.96, 0, 0)], BREMS)
HAGL.ro = .47
HAGL.sikker = .64

SET = .185      # fra sidste udslag til det foerste billede, der er i ro
SKUD = .200     # fra R2 til traefferen ses


class Sigte:
    def __init__(self, s, vaaben):
        self.s, self.v = s, vaaben
        self.slut = 0.          # hvornaar sidste planlagte udslag er ovre
        self.skudtid = -9.      # sidste tryk paa R2
        self.fri = 0.           # foerste tidspunkt, hvor sigtet maa flyttes igen
        self.pos = [0., 0.]     # samlet flytning siden kikkerten aabnede (billedpunkter)

    def rekyl(self, t):
        """Hvor meget billedet (hentet til tiden t) er forskudt af sidste skud."""
        d = t - self.skudtid
        q = self.v.rekyl
        if not q[0][0] <= d <= q[-1][0]:
            return 0., 0.
        T = [a[0] for a in q]
        return float(np.interp(d, T, [a[1] for a in q])), float(np.interp(d, T, [a[2] for a in q]))

    def flyt(self, ex, ey, hurtigt=1.0, felter=(), q=1.):
        """Start en bevaegelse nu (eller naar sidste skud er ude). Blokerer til den er sendt."""
        seq, S = self.v.plan(ex, ey, hurtigt, felter, q)
        if not seq:
            return 0
        t0 = max(now() + .001, self.fri, self.slut)
        self.s.log("sigt", round(ex, 1), round(ey, 1), len(seq), round(S))
        self.slut = self.s.spil(seq, t0=t0)
        self.pos[0] += ex
        self.pos[1] += ey
        return len(seq)

    def drej(self, ax, ay, felter=()):
        """Stor drejning i sigtet. ax, ay er strakt ud (vinkel gange F)."""
        seq, S = self.v.plan_v(ax, ay, 1., felter)
        if not seq:
            return 0
        t0 = max(now() + .001, self.fri, self.slut)
        self.s.log("sigtdrej", round(ax, 1), round(ay, 1), len(seq), round(S))
        self.slut = self.s.spil(seq, t0=t0)
        self.pos[0] += ax
        self.pos[1] += ay
        return len(seq)

    def skyd(self, hold=2, foer=0.):
        """Tryk R2 saa tidligt, vaabnet tillader. Slip efter hold billeder uden at vente."""
        s = self.s
        s.til(max(now(), self.slut - foer, self.skudtid + self.v.interval), True)
        s.ned("r2")
        s.kam.send = None
        self.skudtid = now()
        self.fri = self.skudtid + 1.3 * P
        s.op_senere("r2", self.skudtid + hold * P)
