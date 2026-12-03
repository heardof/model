import json,os
from PIL import Image,ImageDraw,ImageFont
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
items=json.load(open(os.path.join(root,'src/manifest.json')))
cell_w,cell_h=360,470
cols,rows=5,7
W=cols*cell_w; H=rows*cell_h+120
sheet=Image.new('RGB',(W,H),(18,20,24)); d=ImageDraw.Draw(sheet)
font_path='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(sz):
 try: return ImageFont.truetype(font_path,sz)
 except: return ImageFont.load_default()
d.text((40,30),'广州塔·珠江新城 逐栋精细模型 34 栋建筑检查图',font=font(40),fill=(240,235,225))
d.text((40,82),'每栋独立 .blend / 独立 collection / 独立根空物体  |  900×1200 Cycles 检查渲染',font=font(20),fill=(170,165,155))
for i,it in enumerate(items):
 stem=it['file'][:-5]
 p=os.path.join(root,'out/renders/models',stem+'_check.png')
 if not os.path.exists(p):
  cand=[f for f in os.listdir(os.path.join(root,'out/renders/models')) if f.startswith(it['id']+'_') and f.endswith('_check.png')]
  p=os.path.join(root,'out/renders/models',cand[0]) if cand else None
 r,c=divmod(i,cols)
 x=40+c*cell_w; y=120+r*cell_h
 if p and os.path.exists(p):
  im=Image.open(p).convert('RGB'); im.thumbnail((cell_w-24,cell_h-70),Image.LANCZOS)
  sheet.paste(im,(x+(cell_w-24-im.width)//2,y+10))
  label=f'{it["id"]}  {it["name"]}  {it["height"]:g} m'
 else:
  label=f'{it["id"]}  {it["name"]}  MISSING'
 d.text((x+10,y+cell_h-52),label,font=font(18),fill=(235,225,210))
sheet.save(os.path.join(root,'out/renders/逐栋模型_34栋_检查总表.jpg'),quality=92)
print('SHEET_SAVED',sheet.size)
