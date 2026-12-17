import json; from plan3 import *
tr=json.load(open('../track.json'))
call={n:{int(k)+OFF:to_out(v,int(k)+OFF) for k,v in d.items()} for n,d in tr.items()}
json.dump({'N':N,'FPS':FPS,'SRC_N':SRC_N,'call':call},open('data3.json','w')); print(N)
