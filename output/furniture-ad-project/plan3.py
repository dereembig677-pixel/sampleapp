import math
FPS=60; OFF=645; SRC_N=1660; N=SRC_N
W,H=1080,1920; K0=1080/1296
CUTS=[0,226,442,645,645+105,645+291,645+605,SRC_N]
CENTERS=[(540,640),(540,900),(540,1000),(560,760),(640,820),(540,900),(540,860)]
TR=8
def ease_io(p): return 0.5-0.5*math.cos(math.pi*max(0,min(1,p)))
def ease_in3(p): p=max(0,min(1,p)); return p*p*p
def ease_out3(p): p=max(0,min(1,p)); return 1-(1-p)**3
NS=len(CUTS)-1
def shot_of(f):
    for i in range(NS):
        if CUTS[i]<=f<CUTS[i+1]: return i
    return NS-1
def zoom(f):
    i=shot_of(int(f)); a,b=CUTS[i],CUTS[i+1]
    z=1.0+0.055*ease_io((f-a)/(b-a)); blur=0.0
    if i<NS-1 and f>=b-TR: p=(f-(b-TR))/TR; z*=1+0.09*ease_in3(p); blur=ease_in3(p)
    if i>0 and f<a+TR: p=(f-a)/TR; z*=1+0.09*(1-ease_out3(p)); blur=max(blur,1-ease_out3(p))
    return z,CENTERS[i],blur
O=10.75
PUNCHES=[(2.54,0.045),(5.27,0.035),(6.79,0.035),(8.07,0.045),(9.48,0.03)]+[(t+O,a) for t,a in
         [(0.80,0.045),(3.48,0.035),(5.55,0.035),(7.61,0.03),(9.15,0.04),(11.50,0.05),(12.70,0.03),(15.34,0.04)]]
def punch(f):
    t=f/FPS; i=shot_of(int(f)); a=CUTS[i]/FPS; z=1.0; mb=0.0
    for t0,amt in PUNCHES:
        if a<=t0<=t:
            p=(t-t0)/0.32; z*=1+amt*(1-(1-min(p,1))**4)
            if p<1: mb=max(mb,(1-p)*0.7)
    return z,mb
def to_out(pt,f):
    z,c,_=zoom(f); z*=punch(f)[0]; return (c[0]+z*(pt[0]*K0-c[0]), c[1]+z*(pt[1]*K0-c[1]))
