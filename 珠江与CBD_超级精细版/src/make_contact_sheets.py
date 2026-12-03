import os, json
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
manifest=json.load(open(os.path.join(ROOT,'src','manifest.json')))
font_path='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font=ImageFont.truetype(font_path, 22)
small=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 17)
# building contact sheet 6 x 6
cols=6; rows=6; tw,th=280,350; gap=12; label_h=58
W=cols*tw+(cols+1)*gap; H=rows*(th+label_h)+(rows+1)*gap
img=Image.new('RGB',(W,H),(12,12,14)); draw=ImageDraw.Draw(img)
draw.text((gap,6),'广州塔·珠江新城 34 栋逐栋模型 · 超级精细版',font=font,fill=(240,220,180))
ok=0
for i,m in enumerate(manifest):
    base=m['file'][:-6]
    p=os.path.join(ROOT,'out','renders','models',f'final_{base}.png')
    if not os.path.exists(p):
        print('MISSING',p); continue
    im=Image.open(p).convert('RGB')
    im.thumbnail((tw,th),Image.LANCZOS)
    col=i%cols; row=i//cols
    x=gap+col*(tw+gap); y=16+label_h+row*(th+label_h+gap)
    # center image
    img.paste(im,(x+(tw-im.width)//2,y+(th-im.height)//2))
    draw.text((x,y+th+6),f"{m['id']}  {m['name']}",font=small,fill=(230,230,225))
    draw.text((x,y+th+27),f"H {m['height']} m",font=small,fill=(150,170,185))
    ok+=1
out1=os.path.join(ROOT,'out','renders','逐栋模型_34栋_超级精细版_检查总表.jpg')
img.save(out1,quality=93)
print('SHEET1',out1,ok)
# roads
roads=json.load(open(os.path.join(ROOT,'src','roads.json')))
cols=6; rows=3; tw,th=300,169; gap=10; label_h=46
W=cols*tw+(cols+1)*gap; H=30+rows*(th+label_h)+(rows+1)*gap
img=Image.new('RGB',(W,H),(12,12,14)); draw=ImageDraw.Draw(img)
draw.text((gap,4),'广州塔·珠江新城 18 条街景道路 · 逐条独立构筑',font=font,fill=(240,220,180))
for i,r in enumerate(roads):
    p=os.path.join(ROOT,'out','renders','roads',f'{r["id"]}_{r["name"]}_detail.png')
    if not os.path.exists(p):
        p=os.path.join(ROOT,'out','renders','roads',f'{r["id"]}_{r["name"]}_overview.png')
    if not os.path.exists(p):
        print('MISSING ROAD',p); continue
    im=Image.open(p).convert('RGB'); im.thumbnail((tw,th),Image.LANCZOS)
    col=i%cols; row=i//cols
    x=gap+col*(tw+gap); y=30+label_h+row*(th+label_h+gap)
    img.paste(im,(x+(tw-im.width)//2,y))
    draw.text((x,y+th+5),f"{r['id']}  {r['name']}",font=small,fill=(230,230,225))
out2=os.path.join(ROOT,'out','renders','街景道路_18条_超级精细版_检查总表.jpg')
img.save(out2,quality=93)
print('SHEET2',out2)
