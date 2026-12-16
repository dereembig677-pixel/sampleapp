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

# ---- v2: zoom punches on keywords (time, amount); reset at each cut
PUNCHES=[(0.80,0.045),(3.48,0.035),(5.55,0.035),(7.61,0.03),(9.15,0.04),(11.50,0.05),(12.70,0.03),(15.34,0.04)]
def punch(f):
    t=f/FPS; i=shot_of(int(f)); a=CUTS[i]/FPS; z=1.0; mb=0.0
    for t0,amt in PUNCHES:
        if a<=t0<=t:
            p=(t-t0)/0.32; z*=1+amt*(1-(1-min(p,1))**4)
            if p<1: mb=max(mb,(1-p)*0.7)
    return z,mb
def to_out(pt,f):
    z,c,_=zoom(f); z*=punch(f)[0]; return (c[0]+z*(pt[0]*K0-c[0]), c[1]+z*(pt[1]*K0-c[1]))
