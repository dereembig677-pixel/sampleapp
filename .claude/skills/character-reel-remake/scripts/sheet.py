import sys,glob;from PIL import Image,ImageDraw
d,out,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);ref=len(sys.argv)>5
fs=sorted(glob.glob(d+'/*.png'));h=w*16//9;n=len(fs);r=-(-n//cols);k=2 if ref else 1
S=Image.new('RGB',(cols*(w+4),r*k*(h+4)))
for i,f in enumerate(fs):
    x,y=(i%cols)*(w+4),(i//cols)*k*(h+4);num=int(float(f.split('/')[-1][:-4]))
    S.paste(Image.open(f).convert('RGB').resize((w,h),3),(x,y+(h+4 if ref else 0)))
    if ref:S.paste(Image.open(f'ref/f/{num:03d}.png').convert('RGB').resize((w,h),3),(x,y))
    ImageDraw.Draw(S).text((x+4,y+4),str(num),fill='yellow')
S.save(out,quality=90)
