import sys;from PIL import Image,ImageDraw
out,w,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);L=eval(sys.argv[4]);L=list(L);h=w*16//9;r=-(-len(L)//cols);S=Image.new('RGB',(cols*(w+4),r*2*(h+4)))
for i,f in enumerate(L):
    x,y=(i%cols)*(w+4),(i//cols)*2*(h+4)
    S.paste(Image.open(f'ref/f/{f:03d}.png').convert('RGB').resize((w,h),3),(x,y));S.paste(Image.open(f'R/out/{f:03d}.png').resize((w,h),3),(x,y+h+4));ImageDraw.Draw(S).text((x+4,y+4),str(f),fill='yellow')
S.save(out,quality=88)
