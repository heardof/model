# 广州塔·珠江与CBD · 超级精细版

本工程把广州塔—珠江新城核心区拆成 **34 栋独立建筑 + 18 条独立街景道路**，每栋/每条都单独建模、单独保存 `.blend`、单独渲染，最后再合成一张全景。

## 交付结构

- `out/models/`：34 栋建筑独立 `.blend`（广州塔、西塔 IFC、东塔 CTF、中信广场、30 栋塔楼/酒店/文化建筑）。
- `out/models/roads/`：18 条道路独立 `.blend`（每条道路单独 collection + 独立根空物体）。
- `out/renders/models/`：34 张逐栋定妆照（1500×1875，44 samples，Cycles）。
- `out/renders/roads/`：每条道路的 `detail` 近景 + `overview` 全景，共 36 张。
- `out/renders/逐栋模型_34栋_超级精细版_检查总表.jpg`：34 栋总表。
- `out/renders/街景道路_18条_超级精细版_检查总表.jpg`：18 条道路总表。
- `out/renders/广州塔_珠江CBD_超级精细版_逐栋与街道_3200x2000_final.png`：最终合成景图。
- `out/广州塔_珠江_CBD_超级精细版_逐栋与街道.blend`：最终合成场景（建筑 + 道路 + 桥 + 电车站）。

## 道路清单

R01 临江大道 · R02 阅江西路 · R03 艺洲路 · R04 双塔路 · R05 花城大道 · R06 金穗路 · R07 华夏路 · R08 珠江西路 · R09 珠江东路 · R10 冼村路 · R11 猎德大道 · R12 海清路 · R13 磨碟沙路 · R14 新港东路 · R15 阅江中路 · R16 海心沙环路 · R17 琶洲大道 · R18 中轴大道。

每条道路都包含：沥青/基层、人行道与路缘石、自行车带、车道虚线/边缘线/黄色中线、斑马线/停止线、红绿灯、行道树、路灯、公交站、路牌、树池、车挡、排水篦子与低多边形车辆。

## 建模精度边界

- 塔楼以公开照片、高度、层数为依据做 **外观构件级** 模型：核心筒、幕墙、竖肋、冠部、裙楼店面、空中大堂、屋顶设备等。
- 30 栋塔楼的平面坐标按珠江新城相对关系近似排布，不是 OSM 测绘坐标；高度采用公开资料值。
- 文化建筑为外观构件级（非施工图/BIM 级）；省博、大剧院、体育场已按“加深/降端墙/环形开口”修正后重建。
- 道路为街景构件级，不是交通工程设计的逐车道断面图。

## 复现

```bash
# 单栋
blender -b -P src/buildings/06_gsi.py
# 道路
blender -b -P src/build_roads.py
# 合成
blender -b -P src/compose_scene.py
# 单栋定妆照
blender -b -P src/render_model_hero.py -- out/models/06_广晟国际大厦_360m.blend out/renders/models/final_06_广晟国际大厦_360m.png 44 1500 1875
# 道路近景/全景
blender -b -P src/render_road.py -- out/models/roads/R01_临江大道_2300m.blend out/renders/roads/R01_临江大道_detail.png 2300 46 detail
```
