import math, json
FPS=60; SRC_N=1015; SRC_DUR=SRC_N/FPS          # 16.917
END_DUR=2.5; DUR=SRC_DUR+END_DUR; N=int(round(DUR*FPS))
W,H=1080,1920; K0=1080/1296
CUTS=[0,105,291,605,SRC_N]                      # shot start frames
CENTERS=[(560,760),(640,820),(540,900),(540,860)]
TR=8                                            # zoom-through frames each side of a cut
def ease_io(p): return 0.5-0.5*math.cos(math.pi*max(0,min(1,p)))
def ease_in3(p): p=max(0,min(1,p)); return p*p*p
def ease_out3(p): p=max(0,min(1,p)); return 1-(1-p)**3
def shot_of(f):
    for i in range(4):
        if CUTS[i]<=f<CUTS[i+1]: return i
    return 3
def zoom(f):
    """zoom factor and centre (output coords) for source frame f (float ok)"""
    i=shot_of(int(f)); a,b=CUTS[i],CUTS[i+1]
    z=1.0+0.055*ease_io((f-a)/(b-a))            # slow push-in over the whole shot
    blur=0.0
    if i<3 and f>=b-TR:                          # zoom-through out of the shot
        p=(f-(b-TR))/TR; z*=1+0.09*ease_in3(p); blur=ease_in3(p)
    if i>0 and f<a+TR:                           # and into the next one
        p=(f-a)/TR; z*=1+0.09*(1-ease_out3(p)); blur=max(blur,1-ease_out3(p))
    return z,CENTERS[i],blur
def to_out(pt,f):
    z,c,_=zoom(f); return (c[0]+z*(pt[0]*K0-c[0]), c[1]+z*(pt[1]*K0-c[1]))
