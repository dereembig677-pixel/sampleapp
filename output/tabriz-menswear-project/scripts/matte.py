# Person matte with rembg (ONNX). usage: python matte.py model start end step offset
import sys, os, time, onnxruntime as ort
from rembg import new_session, remove
from PIL import Image
so = ort.SessionOptions(); so.enable_cpu_mem_arena = False; so.intra_op_num_threads = int(os.environ.get('THREADS', '1'))
model, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
step, off = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 0)
s = new_session(model, sess_opts=so)
os.makedirs('matte_raw', exist_ok=True)
for i in range(a + off, b + 1, step):
    src = 'frames/%04d.jpg' % i; out = 'matte_raw/%04d.png' % i
    if os.path.exists(out) or not os.path.exists(src): continue
    t = time.time()
    im = Image.open(src).convert('RGB').resize((720, 1280))
    remove(im, session=s, only_mask=True).resize((1080, 1920), Image.BILINEAR).save(out)
    print(i, round(time.time() - t, 2), flush=True)
