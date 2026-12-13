"""PsConnector on Windows. Read raw RGB and time observations on one clock."""
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter_ns, sleep
import hashlib
import sys
import zlib
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
from lokale_filer import BASE, ROOT, REFS, RUNS, viewer
def ms():
    return perf_counter_ns()/1_000_000
def wait_ms(deadline):
    remaining=deadline-ms()
    if remaining>0:sleep(remaining/1000)
    return ms()-deadline
@dataclass(slots=True)
class Sample:
    rgb: np.ndarray
    gray: np.ndarray
    begin: float
    received: float
    ready: float
    key: int
    @property
    def bgr(self):
        return cv.cvtColor(self.rgb,cv.COLOR_RGB2BGR)
    def timing(self):
        return {'read_ms':round(self.received-self.begin,4),'conversion_ms':round(self.ready-self.received,4),'host_ms':round(self.ready,4),'fingerprint':self.key}
def capture(source):
    start=ms()
    w,h,buf=source.frame()
    end=ms()
    if (w,h,len(buf))!=(1280,720,1280*720*3):
        raise ValueError(f'Forkert format {w}x{h}')
    rgb=np.frombuffer(buf,np.uint8).reshape((720,1280,3))
    gray=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
    # A content fingerprint is not a decoder frame number.
    key=zlib.crc32(gray)
    return Sample(rgb,gray,start,end,ms(),key)
def passive(source,n=50,interval=20):
    if source.playing():raise RuntimeError('Afspilning i gang')
    rows=[]
    t=ms()
    for i in range(n):
        wait_ms(t+i*interval)
        sample=capture(source)
        rows.append(sample.timing())
        if ms()>t+(i+1)*interval:
            t=ms()-i*interval
    return rows,sample
