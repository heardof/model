# 珠江与CBD — 广州塔、珠江新城天际线精细模型

本项目按“逐栋独立建模、再统一合成”的方式重建广州塔周边的珠江与 CBD 天际线。所有几何使用 **米制单位、Z 轴向上**，每栋楼先在自己的 `.blend` 中从 0 开始建，再按真实经纬度换算到广州塔塔轴原点的局部坐标。

> 说明：广州塔、西塔 IFC、东塔 CTF、中信广场以及珠江主江槽按公开高度/坐标与真实尺度建模；背景 2164 栋城市体量为程序化肌理填充，不是逐栋测绘数据。项目没有取得 OSM 建筑 footprint（Overpass API 请求失败），因此不能宣称“全城测绘级 1:1”。地标塔楼本身按楼层数、层高、收分、切角、幕墙网格、塔冠和天线逐层生成。

## 逐栋模型清单

| 序号 | 模型 | 高度 | 层数 | 局部坐标 (X 东, Y 北) | 文件 |
|---|---|---|---|---|---|
| 00 | 广州塔 Canton Tower | 600 m（含桅杆） | — | (0, 0) | `models/00_广州塔_1比1模型.blend` |
| 01 | 西塔 / 广州国际金融中心 IFC | 440.75 m | 103 | (-92.4, +1255.5) | `models/01_西塔_IFC_440m.blend` |
| 02 | 东塔 / 广州周大福金融中心 CTF | 530 m | 111 | (+167.0, +1248.2) | `models/02_东塔_CTF_530m.blend` |
| 03 | 中信广场 CITIC Plaza | 322 m 屋面 / 390.2 m 含天线 | 80 | (+29.3, +3943.0) | `models/03_中信广场_390m.blend` |
| 04 | 珠江岸线、海心沙、猎德大桥、海心桥 | 江宽约 420 m | — | 世界坐标 | `models/04_珠江岸线与桥梁.blend` |
| 05a | 珠江城大厦 Pearl River Tower | 309 m | 71 | (-350, +1500) | `models/05a_珠江城大厦_309m.blend` |
| 05b | 利通广场 Leatop Plaza | 303 m | 65 | (+500, +1450) | `models/05b_利通广场_303m.blend` |
| 05c | 富力中心 R&F Center | 268 m | 60 | (-600, +1300) | `models/05c_富力中心_268m.blend` |
| 05d | 广州银行大厦 Guangzhou Bank | 267 m | 58 | (+650, +1750) | `models/05d_广州银行大厦_267m.blend` |
| 06 | 合成全景 | — | — | — | `out/广州塔_珠江_CBD_精细版.blend` |

经纬度基准（广州塔塔轴）：`23.1065 N, 113.3245 E`。局部坐标以塔轴为原点，+X 向东、+Y 向北。

### 各塔的建模要点

- **西塔 IFC**：48 m 切角方形平面，向顶部收分至约 34 m；103 层逐层水平楼层带；8 个立面分区各 13 个 30 m 模块的 X 形斜方格；4 个角部巨型柱；裙楼、雨棚、300 m 高空大堂、塔冠与航空障碍灯。
- **东塔 CTF**：四段收分——22–180 m / 180–360 m / 360–500 m / 500–530 m；凹角方形平面；111 层逐层带；立面竖向鳍片；每段退台檐口；塔冠灯廊、机电百叶、裙楼与航空障碍灯。
- **中信广场**：80 层、322 m 屋面；46 m 切角平面；双 68 m 天线（总高 390.2 m）；两座 120 m 侧翼；裙楼与入口雨棚。
- **珠江**：420 m 宽主江槽，正弦弯曲岸线；2.8 m 石砌岸墙、压顶、20 m 滨江步道、栏杆、灯柱、草坪带、行道树；海心沙岛与体育场；猎德大桥（96 m 拱）与海心桥（64 m 拱、步行桥）；三艘游船。
- **次级塔楼**：71/65/60/58 层，逐层水平带 + 竖向幕墙梃 + 随机亮窗；珠江城大厦屋顶双风机与南立面风机槽。

## 渲染

- `renders/广州塔_珠江_CBD_全景_3200x2000.png` — 主图，3200×2000，Cycles 48 samples，AgX；左右半幅分别渲染后拼接，规避 4.1MP 一次性降噪的内存峰值。
- `renders/models/01_IFC_check.png`、`02_CTF_check.png`、`03_CITIC_check.png`、`04_river_check.png`、`05a_check.png`、`05b_check.png`、`05c_check.png`、`05d_check.png` — 单栋检查渲染。
- `renders/00_广州塔_1比1_黄昏主图.png` 等 — 沿用上一版广州塔单体成品图。

## 源文件与复现

- `src/detail_lib.py` — 共用几何/材质构造库（锥形棱柱、楼层带、幕墙梃、斜撑、亮窗、圆柱等）。
- `src/models/01_ifc_west.py` … `05_secondary.py` — 逐栋建模脚本。
- `src/06_compose_final.py` — 删除原程序化体量，按真实坐标 append 各栋与珠江，重设黄昏灯光/相机。
- `src/enhance_final.py` — 背景城市窗点、水面与桥灯增强。
- `src/render_final.py` — 3200×2000 成品渲染参数。
- `src/render_final_halves.py` — 3200×2000 左右半幅渲染并拼接，用于规避降噪内存峰值。
- `src/render_single.py` — 单栋 3/4 视角检查渲染。

复现单栋：

```bash
blender -b -P src/models/01_ifc_west.py
blender -b -P src/models/02_ctf_east.py
blender -b -P src/models/03_citic.py
blender -b -P src/models/04_pearl_river.py
blender -b -P src/models/05_secondary.py
```

合成需要先有旧版程序化基础场景 `out/广州塔_珠江与CBD_场景.blend`，再运行：

```bash
blender -b -P src/06_compose_final.py
blender -b -P src/enhance_final.py
blender -b -P src/add_hero_lights.py
```

## 已知边界

1. 背景城市体量为程序化体量，不是逐栋 OSM/测绘 footprint。
2. 塔楼立面为按公开资料重建的参数化幕墙，不是厂家 BIM 构件级模型。
3. 珠江岸线使用正弦拟合，桥梁跨度/拱高为按实景比例的近似；没有做水文测量。
4. 若需严格测绘级 1:1，需要提供/接入 OSM footprint、LiDAR 点云或城市 BIM 数据后替换 background city 与地形。
