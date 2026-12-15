"""Active round, stage and penalty checks."""
import cv2 as cv
import numpy as np
from .images import image, match

hudref = image("hud.jpg")
endref = image("end-hud.jpg", optional=True)

def score_lines(f,base=hudref,dy=0):
    def edges(im,x,y,w,h):
        return cv.Canny(cv.cvtColor(im[y:y+h,x:x+w],cv.COLOR_BGR2GRAY),50,125)
    points=[]
    for x,y,w,h in ((1129,565,86,20),(1141,605,69,20)):
        y+=dy
        v=edges(f,x-13,y-14,w+26,h+28)
        a=edges(base,x,y,w,h)
        points.append(round(cv.minMaxLoc(cv.matchTemplate(v,a,cv.TM_CCORR_NORMED))[1],2))
    return points
def penalty(f):
    b,g,r=cv.split(f[54:100,520:760])
    return int(np.sum((r>139)&(g<101)&(b<126)))>550
def active(f):
    src=cv.cvtColor(f[550:685,1100:1220],cv.COLOR_BGR2GRAY)
    tpl=cv.cvtColor(hudref[561:629,1120:1212],cv.COLOR_BGR2GRAY)
    if cv.minMaxLoc(cv.matchTemplate(src,tpl,cv.TM_CCOEFF_NORMED))[1]>.62:return True
    if min(score_lines(f))>=.59 or (endref is not None and min(score_lines(f,endref,38))>=.59):return True
    # Striped tape crossing the counter can spoil whole-box correlation.
    return (match(f,hudref,(1134,605,1210,625))>.87
            and match(f,hudref,(1125,564,1215,591))>.61)
def hud_stage(f):
    return match(f,hudref,(561,678,725,701))>.52
