import os
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=os.path.join(ROOT,'out','renders','_final_tiles')
order=[(0,0),(1,0),(0,1),(1,1)]
ims=[Image.open(os.path.join(D,f'tile_{i}.png')).convert('RGB') for i in range(4)]
w,h=ims[0].size
sheet=Image.new('RGB',(w*2,h*2))
for i,(cx,cy) in enumerate(order): sheet.paste(ims[i],(cx*w,cy*h))
out=os.path.join(ROOT,'out','renders','广州塔_珠江_CBD_全量街区_超级精细版_3200x2000_48s.png')
sheet.save(out,quality=96)
print('STITCHED',sheet.size,out)
