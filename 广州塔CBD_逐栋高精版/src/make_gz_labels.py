from PIL import Image, ImageDraw, ImageFont
W,H=3000,2400
X0,X1=-14700.0,14700.0
Y0,Y1=-7060.0,16460.0
img=Image.new('RGBA',(W,H),(0,0,0,0))
d=ImageDraw.Draw(img)
fp='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def P(x,y): return ((x-X0)/(X1-X0)*W, (Y1-y)/(Y1-Y0)*H)
def txt(s,x,y,px,col=(24,34,44,235),halo=(255,252,242,220)):
    f=ImageFont.truetype(fp,px)
    p=P(x,y)
    bb=d.textbbox((0,0),s,font=f)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]
    p=(p[0]-tw/2-bb[0],p[1]-th/2-bb[1])
    for dx,dy in ((-3,0),(3,0),(0,-3),(0,3),(-2,-2),(2,-2),(-2,2),(2,2)):
        d.text((p[0]+dx,p[1]+dy),s,font=f,fill=halo)
    d.text(p,s,font=f,fill=col)
for s,x,y,z in [('天 河 区',2600,5200,74),('越 秀 区',-3000,2700,80),('海 珠 区',-4200,-2600,78),
                ('荔 湾 区',-7250,1050,58),('白 云 区',800,6600,74),('黄 埔 区',9200,4200,62),('番 禺 区',5200,-6100,70)]:
    txt(s,x,y,z)
txt('白 云 山',2200,13200,76)
txt('珠  江',-3900,650,52)
for s,x,y,z in [('广州塔',0,-560,30),('珠江新城',250,3000,30),('琶 洲',5900,900,28),('沙 面',-2250,560,22),('二沙岛',0,650,22)]:
    txt(s,x,y,z)
# title block
txt('广州主城区',-11200,-5750,100,(18,28,38,255),(255,250,238,230))
f=ImageFont.truetype(fp,34)
d.text(P(-11200,-6150),'GUANGZHOU MAIN URBAN AREA  ·  3D MASSING MAP  ·  2026',font=f,fill=(30,42,52,230))
img.save('/tmp/gz_labels.png')
print(img.size)
