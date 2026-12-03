# 广州塔·珠江与 CBD — 全量街区超级精细版（2026-12-03）

## 目录结构
- `src/`：全部建模库与脚本
  - `detail_lib.py` 基础 Builder/PBR；`city_lib.py` 塔楼；`cultural_lib.py` 文化建筑
  - `fabric_lib.py` 街区建筑；`tree_lib.py` 树木；`road_lib.py` 道路；`bridge_lib.py` 桥梁
  - `manifest.json` 34 栋地标；`fabric.json` 190 栋街区；`roads.json` 18 条道路
  - `compose_scene.py` 合成；`render_model_hero.py` 逐栋渲染；`render_road*.py` 逐条道路渲染
- `out/models/`：34 栋地标独立 `.blend` + `fabric/` 190 栋独立 `.blend` + `roads/` 18 条独立 `.blend` + 4 座桥梁 + 电车站 + `City_Vegetation.blend`
- `out/renders/models/`：34 张逐栋定妆照（1200×1500 / 28 samples）
- `out/renders/roads/`：18 张逐条道路 overview（1200×675 / 28 samples）
- `out/renders/广州塔_珠江_CBD_全量街区_超级精细版_3200x2000_48s.png`：全量终渲（3200×2000）
- `out/renders/逐栋定妆照_34栋_总表.jpg`、`逐条道路_18条_总表.jpg`：检查总表

## 规模
- 34 栋真实尺度地标（00 广州塔 600m、01 西塔 440.75m、02 东塔 530m、03 中信 390.2m 等）
- 190 栋街区建筑（12–100m），逐栋独立文件，含店面玻璃/竖梃/阳台/空调位/屋顶设备/店招，地面层含大堂、电梯厅、前台、闸机、暖光灯带，商铺含货架
- 268 棵独立树木/灌木（阔叶榕、木棉、棕榈、香樟、灌木），覆盖花城广场、海心沙、珠江公园、磨碟沙、会展公园、二沙岛、珠江新城绿轴、海珠湖
- 18 条道路，每条独立文件：路面/基层/人行道/非机动车道/标线/斑马线/信号灯/行道树/路灯/公交站/路牌/树池/车挡/排水篦子/车辆
- 4 座桥梁：海心桥、猎德大桥、广州大桥、海印大桥
- 合成场景：3,233 objects / 2,944 meshes

## 边界说明
1. **“周边所有建筑”为程序化街区近似**：Overpass/OSM 多端点在执行环境返回 406/连接重置，openstreetmap.org 503，无法抓取真实全量 footprint。190 栋按路网、地块、地标避让生成，不代表每一栋真实门牌；34 栋地标为真实尺度/坐标。
2. **内部细节层级**：街区建筑做到「地面公共大堂/商铺内景 + 标准层外围护」；34 栋地标以外部幕墙、冠部、裙楼、入口与公共部位为主，未逐层剖切到每间办公室/客房。
3. **全量合成场景 `.blend`（219 MB）超出 GitHub 单文件 100 MB 限制**，未入库；通过交付链接获取。仓库内保留全部 34+190 栋、18 条道路、4 座桥、树木的独立 `.blend`，可由 `src/compose_scene.py` 重新合成。

## 复现
```bash
blender -b -P src/compose_scene.py          # 合成全量场景
blender -b -P src/render_final_tiles.py     # 3200×2000 四块分块终渲
python3 src/stitch_final_tiles.py           # 拼接
```
