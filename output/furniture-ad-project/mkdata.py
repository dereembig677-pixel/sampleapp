import json; from plan import *
tr=json.load(open('../track.json'))
words=json.load(open('../words.json'))
call={}
for name,d in tr.items():
    call[name]={int(k):to_out(v,int(k)) for k,v in d.items()}
json.dump({'N':N,'FPS':FPS,'SRC_N':SRC_N,'call':call},open('data.json','w'))
print(N, call['sofa2'][130], call['sofa3'][330])
