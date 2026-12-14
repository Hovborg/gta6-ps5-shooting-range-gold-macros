"""Fast checks for an archived 1280x720 GTA VI Saloon Beginner layout."""
from frames import *

def gain(a, b):
    # Only the older step recordings need the extra score templates.
    from score_guard import gain as compare
    return compare(a, b)

def points_differ(a,b):
    delta=gain(a,b)
    return delta is not None and 0<delta<=750 and delta%25==0
def normscore(a,b):
    return round(cv.minMaxLoc(cv.matchTemplate(a,b,cv.TM_CCOEFF_NORMED))[1],3)
def contrast(ar):
    f=ar.astype(np.float32)
    return f-cv.GaussianBlur(f,(5,5),1.45)
def label(g):
    return contrast(g[516:543,1118:1214])
def game_image(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    g = cv.imread(str(path), 0)
    if g is None or g.shape != (720, 1280):
        raise ValueError(f"Forventede 1280 × 720 i {path.name}")
    return g


def __getattr__(name):
    if name == "double_label":
        return label(game_image(BASE / "000905_round100/20c.png"))
    raise AttributeError(name)


class Arcade:
    """Der skal kun bruges tæller, overskrift og genstartsfelt på disse baner."""
    def __init__(self):
        bank = BASE / "saloon315.npz"
        if bank.is_file():
            with np.load(bank, allow_pickle=False) as data:
                self.r = {key: data[key] for key in ("hud", "header", "retry")}
            double = game_image(BASE / "000905_round100/20c.png")
        else:
            result = game_image(BASE / "resultat.png")
            self.r = {"header": result[72:100, 556:723], "retry": result[646:668, 1167:1257],
                      "hud": [label(game_image(BASE / "enkelt.png"))]}
            double = game_image(BASE / "dobbelt.png")
        self.r["double"] = label(double)

    def hud(self, f):
        return hud_screen(f.gray, f.rgb, self.r)


def hud_screen(g,rgb,ref):
    title=label(g)
    if max(normscore(title,h) for h in (*ref['hud'],ref['double']))<=.82:return False
    if normscore(g[72:100,556:723],ref['header'])>=.55:return False
    if normscore(contrast(g[646:668,1167:1257]),contrast(ref['retry']))>=.6:return False
    r,g,b=cv.split(rgb[637:663,1164:1259])
    white=int(np.count_nonzero((r>154)&(b>150)&(g>150)))
    red=(r>150)&(b<108)&(g<105)
    if white>160 and int(red.sum())<60:return True
    # Saloon's clock flashes red during the last five seconds.
    return white<60 and 180<int(red.sum())<860 and all(chunk.sum()>22 for chunk in np.array_split(red,4,axis=1))
yy,xx=np.mgrid[:40,:160]
bins=((yy//8)*20+(xx//8))*9
def directions(small):
    gx=cv.Sobel(small,cv.CV_32F,1,0,ksize=3)
    gy=cv.Sobel(small,cv.CV_32F,0,1,ksize=3)
    mag,orientation=cv.cartToPolar(gx,gy,angleInDegrees=True)
    group=bins+np.floor((orientation+10)/20).astype(np.int32)%9
    counts=np.bincount(group.ravel(),weights=mag.ravel(),minlength=900)
    cells=counts.reshape(100,9).astype(np.float32)
    cells/=np.sqrt(np.sum(cells*cells,axis=1,keepdims=True)+10000)
    return cv.normalize(cells,None).ravel()
def architecture(g):
    small=cv.resize(g[60:300,100:1100],(160,40),interpolation=cv.INTER_AREA)
    h=directions(small)
    light=cv.resize(small,(40,10),interpolation=cv.INTER_AREA).astype(np.float32)
    c=cv.normalize(light-light.mean(),None).ravel()
    return h,c
def score(g,ref):
    h,c=architecture(g)
    a=np.einsum('ij,j->i',ref['hog'],h)
    b=np.einsum('ij,j->i',ref['light'],c)
    # Compare both signatures to the SAME source frame.
    return float(np.max(np.minimum(a-.80,b-.50))),float(a.max()),float(b.max())

def similar(g,rect,r):
    x,y,a,b=rect
    return normscore(g[y:b,x:a],r[y:b,x:a])


def require_hunting_master_retry(frame):
    """Check both the Hunting Master title and the highlighted restart row."""
    ref = game_image(BASE / "huntMasterRetry.png")
    gray = frame.gray
    title = gray[110:142, 1010:1256]
    choice = gray[155:221, 936:1260]
    if not (title.std() > 1 and choice.std() > 1
            and ref[110:142, 1010:1256].std() > 1 and ref[155:221, 936:1260].std() > 1
            and similar(gray, (936, 155, 1260, 221), ref) > .88
            and normscore(contrast(title), contrast(ref[110:142, 1010:1256])) > .88
            and gray[170:190, 1070:1090].mean() > 130):
        raise ValueError("Hunting Master • markér genstart i pausemenuen.")


def require_griffin_retry(frame, level="Beginner"):
    """Verify the 3-Point difficulty and the highlighted Restart Challenge item."""
    menus = {"Beginner": "065534_GRestart.png", "Intermediate": "072231_GISelect.png",
             "Advanced": "073309_GARestart.png"}
    ref = game_image(BASE / "naarHunting" / menus[level])
    gray = frame.gray
    title = gray[110:141, 1082:1260]
    choice = gray[157:226, 945:1260]
    if not (title.std() > 1 and choice.std() > 1
            and ref[110:141, 1082:1260].std() > 1 and ref[157:226, 945:1260].std() > 1
            and similar(gray, (1082, 110, 1260, 141), ref) > .90
            and normscore(contrast(choice), contrast(ref[157:226, 945:1260])) > .84
            and gray[170:190, 967:997].mean() > 130):
        raise ValueError(f"Griffin 3-Point {level} • markér genstart i pausemenuen.")


class Saloon:
    def __init__(self):
        with np.load(BASE/'saloon315.npz',allow_pickle=False) as pack:
            self.r={k:pack[k] for k in pack.files}
        self.r['double']=label(game_image(BASE/'000905_round100/20c.png'))
        self.finish=cv.imread(str(BASE/'231503_round100/result.png'),0)
        self.numbers=[*self.r['digits'],*(cv.imread(str(BASE/'232213_round100'/(tag+'.png')),0)[518:541,1234:1250] for tag in ('16c','18c'))]
        if self.r['hog'].shape!=(315,900):raise ValueError('forkert referencebank')
        evening=BASE/'evening.npz'
        if evening.exists():
            with np.load(evening,allow_pickle=False) as pack:
                for k in ('hog','light'):
                    self.r[k]=np.vstack([self.r[k],pack[k]])
    def hud(self,f):
        return hud_screen(f.gray,f.rgb,self.r)
    def active(self,f):
        return self.hud(f) and score(f.gray,self.r)[0]>=0
    def restart(self,f):
        r=self.r['restart_screen']
        title=similar(f.gray,(556,72,723,100),r)
        timeout=similar(f.gray,(560,110,720,151),r)
        if title<=.82 or timeout<=.80:return False
        if similar(f.gray,(1167,646,1257,668),r)>.75:return True
        return title>.93 and timeout>.93 and normscore(contrast(f.gray[646:668,1167:1257]),contrast(self.r['retry']))>.90
    def complete(self,f):
        return (self.finish is not None and
                similar(f.gray,(556,72,723,100),self.finish)>.90 and
                similar(f.gray,(539,106,741,155),self.finish)>.89 and
                similar(f.gray,(1167,646,1257,668),self.finish)>.85)
    def paused_restart(self,f):
        return similar(f.gray,(940,104,1260,239),self.r['pause_restart'])>.96
    def paused(self,f):
        return similar(f.gray,(940,104,1260,239),self.r['pause_default'])>.96
    def go(self,f):
        return similar(f.gray,(565,188,708,272),self.r['go'])>.73
    def number(self,f):
        return self._counter(f.gray)
    def _counter(self,gray):
        q=gray[518:541,1234:1250]
        values=[normscore(q,x) for x in self.numbers]
        tens=10 if normscore(label(gray),self.r['double'])>.87 else 0
        return tens+int(np.argmax(values)) if max(values)>.87 else -1
    def bar(self,f):
        ar=f.rgb[577:585,1118:1258].astype(np.int16)
        n=int(np.sum(((ar[:,:,0]-ar[:,:,1])>35).sum(axis=0)>=4))
        return round(n/28) if abs(n-28*round(n/28))<=4 else -1
    def inspect(self,f):
        t=ms()
        panel=self.hud(f)
        confidence=score(f.gray,self.r)[0] if panel else None
        return dict(panel=panel,scene=confidence is not None and confidence>=0,margin=None if confidence is None else round(confidence,4),
                    count=self.number(f) if panel else None,bar=self.bar(f) if panel else None,analysis_ms=round(ms()-t,4))


class _SaloonBooth4(Saloon):
    """Share the counter templates while keeping menus specific to each difficulty."""

    def __init__(self):
        ranch = REFS / "ranch"
        digits = ("sz0p", "sz0c", "sz2c", "snend", "tr6c", "tv8c", "ty10c", "ub16c")
        counters = [game_image(ranch / (name + ".png")) for name in digits]
        counters.extend(game_image(BASE / "232213_round100" / name) for name in ("16c.png", "18c.png"))
        self.numbers = [g[518:541, 1234:1250].copy() for g in counters]
        restart = game_image(BASE / self.timeout_image)
        self.finish = game_image(BASE / self.complete_image)
        self.r = {
            "pause_default": game_image(REFS / self.pause_image),
            "pause_restart": game_image(REFS / self.retry_image),
            "restart_screen": restart,
            "header": restart[72:100, 556:723],
            "retry": restart[646:668, 1167:1257],
            "hud": [label(g) for g in counters],
            "double": label(game_image(BASE / "000905_round100/20c.png")),
        }

    def paused_restart(self, frame):
        # All three menus have the same restart row. Check the title separately.
        gray = frame.gray
        ref = self.r["pause_restart"]
        title = gray[110:141, 1050:1259]
        reference_title = ref[110:141, 1050:1259]
        return (min(title.std(), reference_title.std(), gray[157:239, 945:1260].std(),
                    ref[157:239, 945:1260].std()) > 1
                and normscore(contrast(title), contrast(reference_title)) > .88
                and similar(gray, (945, 157, 1260, 239), ref) > .90
                and gray[170:190, 1070:1090].mean() > 130)

    def require_retry(self, frame):
        if not self.paused_restart(frame):
            raise ValueError(f"Saloon {self.difficulty} • markér genstart i pausemenuen.")


class SaloonBeginner(_SaloonBooth4):
    difficulty = "Beginner"
    timeout_image = "restartbase.png"
    complete_image = "231503_round100/result.png"
    pause_image = "ranch/taopt.png"
    retry_image = "ranch/taoptR.png"

    def paused_restart(self, frame):
        return super().paused_restart(frame) and Saloon.paused_restart(self, frame)


class SaloonIntermediate(_SaloonBooth4):
    difficulty = "Intermediate"
    timeout_image = "naarHunting/052526_sIntRestart.png"
    complete_image = "182059_salStick/final.png"
    pause_image = "timing_live/182059_salStick/before.png"
    retry_image = "timing_live/182059_salStick/selected.png"

    def end_screen(self, frame):
        gray = frame.gray
        failed = self.r["restart_screen"]
        return (similar(gray, (544, 72, 737, 100), failed) > .87 and
                (similar(gray, (529, 107, 756, 151), failed) > .84 or
                 similar(gray, (534, 108, 746, 151), self.finish) > .84))

    def bottom(self, frame):
        return similar(frame.gray, (1166, 641, 1259, 669), self.r["restart_screen"]) > .72


class SaloonMaster(_SaloonBooth4):
    difficulty = "Master"
    timeout_image = "184606_salStick/final.png"
    complete_image = "185902_salStick/final.png"
    pause_image = "timing_live/siCar288139879.png"
    retry_image = "timing_live/siCar288149581.png"

    def __init__(self):
        super().__init__()
        self.active_board = game_image(BASE / "185902_salStick/start.png")
        self.failed = game_image(BASE / "naarHunting/052526_sIntRestart.png")

    def counts(self, frame):
        # Penalties occupy the usual row. Bullseyes are 38 pixels higher.
        return self._counter(np.roll(frame.gray, 38, axis=0)), self._counter(frame.gray)

    def hud(self, frame):
        gray = frame.gray
        ref = self.active_board
        if similar(gray, (1124, 518, 1215, 542), ref) < .69:
            return False
        # A two-digit count shifts the Bullseyes label about ten pixels left.
        return normscore(gray[479:501, 1109:1206], ref[479:501, 1120:1206]) > .70

    def end_screen(self, frame):
        gray = frame.gray
        timeout = self.r["restart_screen"]
        return (similar(gray, (541, 70, 739, 104), timeout) > .838 and
                max(similar(gray, (530, 107, 756, 151), ref)
                    for ref in (timeout, self.finish, self.failed)) > .801)

    def bottom(self, frame):
        return similar(frame.gray, (1166, 641, 1259, 669), self.r["restart_screen"]) > .72
