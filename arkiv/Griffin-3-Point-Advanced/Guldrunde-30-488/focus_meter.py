"""Read the purple Focus meter in the 720p game HUD."""
import numpy as np


def meter(f):
    for y in (30,64,47,81):
        value=row_meter(f,y)
        if value is not None:return value


def row_meter(f,y):
    r,g,b=f.rgb[y-3:y+4,44:198].astype(np.int16).transpose(2,0,1)
    lit=(b>198)&(b-r>41)&(r>g+9)&(g>95)
    fill=lit.sum(axis=0)>=4
    track=(b>95)&(b-r>15)&(r>g-6)
    if np.mean(track)<.85 or np.mean(track[:,0:10])<.77:return None
    if fill.sum()>=150 and np.all(fill[-4:]) and np.median(b[:, -2:])>222:return 100
    return min(99,round(100*fill.sum()/len(fill)))
