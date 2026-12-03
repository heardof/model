import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch
from matplotlib.lines import Line2D
import matplotlib.font_manager as fm

font_path='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
fp=fm.FontProperties(fname=font_path)
font_path_r='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fpr=fm.FontProperties(fname=font_path_r)
plt.rcParams['axes.unicode_minus']=False

# geometry
Z0=-10.0; ZW=278.8; ZT=450.0; ZR=454.0; ZTIP=600.0
A0,B0=40.0,30.0; AW,BW=13.75,10.325; AT,BT=27.0,20.25
TW=(ZW-Z0)/(ZT-Z0)
def smooth(x): return x*x*(3-2*x)
def prof(z):
    t=max(0,min(1,(z-Z0)/(ZT-Z0)))
    if t<=TW:
        u=t/TW; s=smooth(u); a=A0+(AW-A0)*s
    else:
        u=(t-TW)/(1-TW); s=smooth(u); a=AW+(AT-AW)*s
    return a
# layout
fig,ax=plt.subplots(figsize=(16,24),dpi=150)
fig.patch.set_facecolor('#f4f2ec'); ax.set_facecolor('#f4f2ec')
ax.set_xlim(-100,100); ax.set_ylim(-38,640); ax.axis('off')
# grid
for y in range(0,601,50):
    ax.plot([-98,98],[y,y],color='#dfe2e2',lw=.5,zorder=0)
# tower silhouette
zs=[Z0+ (ZT-Z0)*i/160 for i in range(161)]
left=[-prof(z) for z in zs]; right=[prof(z) for z in zs]
poly=list(zip(left,zs))+list(zip(right,zs[::-1]))
ax.add_patch(Polygon(poly,closed=True,facecolor='#e9eef0',edgecolor='#1c3445',lw=1.2,zorder=2,alpha=.95))
# lattice-ish column lines on elevation
for frac in [-0.82,-0.6,-0.38,-0.16,0.16,0.38,0.6,0.82]:
    xs=[frac*prof(z) for z in zs]
    ax.plot(xs,zs,color='#72838c',lw=.45,alpha=.7,zorder=3)
for z in [0,32,84,116,147,168,278.8,334,355,407,433,450,454]:
    w=prof(z)
    ax.plot([-w,w],[z,z],color='#50666f',lw=.55,alpha=.8,zorder=3)
# zones tinted
zones=[(-5,32,'A'),(84,116,'B'),(147,168,'C'),(334,355,'D'),(407,433,'E'),(450,454,'F')]
for z0,z1,l in zones:
    w0=prof(max(z0,Z0)); w1=prof(min(z1,ZT))
    ax.add_patch(Rectangle((-max(w0,w1)*.95,z0),2*max(w0,w1)*.95,z1-z0,facecolor='#bcd2d9',alpha=.25,edgecolor='none',zorder=1))
# antenna mast
ax.plot([0,0],[ZT,ZTIP],color='#d5d9da',lw=6,solid_capstyle='butt',zorder=4)
ax.plot([0,0],[ZT,ZTIP],color='#1c3445',lw=1.2,zorder=4)
# antenna bands
for z in [454,488,520,556,588,600]:
    ax.plot([-1.7,1.7],[z,z],color='#1c3445',lw=.7,zorder=5)
# wheel ring
th=[i*2*math.pi/160 for i in range(161)]
wx=[28.4*math.cos(t) for t in th]; wy=[452.2+3.0*math.sin(t) for t in th]
ax.plot(wx,wy,color='#8c4b3c',lw=1.0,zorder=5)
for i in range(16):
    t=2*math.pi*i/16
    ax.add_patch(plt.Circle((28.4*math.cos(t),452.2+3.0*math.sin(t)),2.0,facecolor='#f9f1df',edgecolor='#8c4b3c',lw=.7,zorder=6))
# ground
ax.plot([-98,98],[0,0],color='#1c3445',lw=2,zorder=5)
ax.plot([-98,98],[Z0,Z0],color='#9aa8ad',lw=.7,ls='--',zorder=4)
# centerline
ax.plot([0,0],[Z0,ZTIP],color='#b9c4c7',lw=.5,ls=(0,(4,3)),zorder=1)
# base and roof
ax.plot([-A0,A0],[0,0],color='#1c3445',lw=1.2)
ax.plot([-AT,AT],[ZT,ZT],color='#1c3445',lw=1.2)
# dimension helper
def vdim(x, y0, y1, label, side='right', color='#1c3445'):
    if side=='right':
        ax.annotate('',xy=(x,y1),xytext=(x,y0),arrowprops=dict(arrowstyle='<|-|>',color=color,lw=.8,mutation_scale=8))
        ax.text(x+3,(y0+y1)/2,label,rotation=90,va='center',ha='left',fontsize=15,fontproperties=fp,color=color)
    else:
        ax.annotate('',xy=(x,y1),xytext=(x,y0),arrowprops=dict(arrowstyle='<|-|>',color=color,lw=.8,mutation_scale=8))
        ax.text(x-3,(y0+y1)/2,label,rotation=90,va='center',ha='right',fontsize=15,fontproperties=fp,color=color)
def hdim(y,x0,x1,label,above=True):
    ax.annotate('',xy=(x1,y),xytext=(x0,y),arrowprops=dict(arrowstyle='<|-|>',color='#8c4b3c',lw=.8,mutation_scale=8))
    ax.text((x0+x1)/2,y+(9 if above else -9),label,ha='center',va='bottom' if above else 'top',fontsize=14,fontproperties=fp,color='#8c4b3c')
# vertical dims
vdim(61,0,600,'总高 600 m',side='right')
vdim(-61,0,454,'主塔 454 m',side='left')
vdim(47,454,600,'天线 146 m',side='right')
# horizontal dims
hdim(-15,-A0,A0,'底部椭圆 80 × 60 m  @ -10 m',above=True)
hdim(ZW+7,-AW,AW,'腰部 27.5 × 20.65 m  @ 278.8 m',above=True)
hdim(ZT+7,-AT,AT,'顶部椭圆 54 × 40.5 m  @ 450 m',above=True)
# small leaders
ax.annotate('',xy=(-AW,ZW),xytext=(-36,ZW),arrowprops=dict(arrowstyle='-',lw=.7,color='#8c4b3c'))
ax.annotate('',xy=(AT,ZT),xytext=(38,ZT),arrowprops=dict(arrowstyle='-',lw=.7,color='#8c4b3c'))
# zone labels
for z0,z1,l in zones:
    ax.text(31,max(z0,z1),l,fontsize=13,fontproperties=fp,color='#2c5966',va='bottom')
# title & notes
ax.text(-95,625,'广州塔 / CANTON TOWER',fontsize=29,fontproperties=fp,color='#1c3445',va='top')
ax.text(-95,610,'1:1 参数化结构模型 · 尺寸与标高校核图',fontsize=14,fontproperties=fpr,color='#52646b',va='top')
ax.text(-95,570,'24 根钢管混凝土斜柱    46 道钢环梁    1104 根斜撑',fontsize=14,fontproperties=fp,color='#1c3445')
ax.text(-95,553,'核心筒 17 × 14 m    5 个封闭功能区 + 4 段透空区',fontsize=14,fontproperties=fp,color='#1c3445')
ax.text(-95,536,'塔顶摩天轮 Ø45 m · 16 个球舱    488 m 户外观景平台',fontsize=14,fontproperties=fp,color='#1c3445')
# legend bottom
ax.text(-95,-27,'注：模型以公开资料中的控制尺寸重建；单位 m。标高以地面 ±0.000 计，基础椭圆位于 -10 m。',fontsize=11,fontproperties=fpr,color='#5c6a70')
ax.text(-95,-34,'资料来源：广州塔官网、广州市文广旅局、广州市外事办、同济大学风洞试验论文。',fontsize=10,fontproperties=fpr,color='#7a878c')
# subtle border
ax.add_patch(Rectangle((-98,-37),196,674,fill=False,edgecolor='#c9cfce',lw=.7))
fig.tight_layout(pad=0)
fig.savefig('/home/user/Doubao/chats/38457656462968578/models/20261203-广州塔_CantonTower/out/renders/广州塔_1比1_尺寸图.png',dpi=150,facecolor=fig.get_facecolor())
print('tech sheet saved')
