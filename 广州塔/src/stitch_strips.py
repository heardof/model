from PIL import Image
import os
ROOT='/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower'
OUT=os.path.join(ROOT,'out','renders')
def stitch(tag, outname, N=6, W=3200, H=4800, OVER=64):
    canvas=Image.new('RGB',(W,H),(0,0,0))
    for i in range(N):
        im=Image.open(os.path.join(OUT,f'strip_{tag}_{i:02d}.png')).convert('RGB')
        y1=min(1.0,(i+1)/N+OVER/H)
        top=int(round(y1*H-(i+1)*H/N))
        bottom=int(round(y1*H-i*H/N))
        core=im.crop((0,top,W,bottom))
        canvas.paste(core,(0,(N-i-1)*H//N))
    canvas.save(os.path.join(OUT,outname))
    print('STITCHED',outname,canvas.size)
stitch('hero','广州塔_1比1_黄昏主图_3200x4800.png')
