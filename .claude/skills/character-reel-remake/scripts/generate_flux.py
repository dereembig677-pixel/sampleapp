import torch,sys,json,time,gc,os,hashlib
from PIL import Image
from diffusers import Flux2KleinPipeline
torch.set_num_threads(4)
jobs=json.load(open(sys.argv[1]))
M='klein'
from transformers import AutoTokenizer
need=[]
def key(p):return 'gen/emb_'+hashlib.md5(p.encode()).hexdigest()+'.pt'
if any(not os.path.exists(key(j['prompt'])) for j in jobs):
    pipe=Flux2KleinPipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=torch.bfloat16)
    for j in jobs:
        if not os.path.exists(key(j['prompt'])):
            with torch.no_grad(): e,_=pipe.encode_prompt(prompt=j['prompt'])
            torch.save(e,key(j['prompt']))
    del pipe;gc.collect()
print('emb ok',flush=True)
pipe=Flux2KleinPipeline.from_pretrained(M,text_encoder=None,tokenizer=None,torch_dtype=torch.bfloat16)
for j in jobs:
    for s in j.get('seeds',[0]):
        t=time.time()
        ims=[Image.open(p).convert('RGB') for p in j.get('images',[])] or None
        with torch.no_grad():
            im=pipe(image=ims,prompt_embeds=torch.load(key(j['prompt'])),width=j['w'],height=j['h'],num_inference_steps=j.get('steps',4),guidance_scale=1.0,generator=torch.Generator().manual_seed(s)).images[0]
        im.save(f"gen/{j['name']}_{s}.png");print(j['name'],s,time.time()-t,flush=True)
