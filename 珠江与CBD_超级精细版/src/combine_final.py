from PIL import Image
import os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a=Image.open(os.path.join(root,'out/renders/_hero_super_0.png'))
b=Image.open(os.path.join(root,'out/renders/_hero_super_1.png'))
w=a.width+b.width; h=max(a.height,b.height)
img=Image.new('RGB',(w,h)); img.paste(a,(0,0)); img.paste(b,(a.width,0))
out=os.path.join(root,'out/renders/广州塔_珠江CBD_超级精细版_逐栋与街道_3200x2000_final.png')
img.save(out,quality=96); print('COMBINED',out,img.size)
