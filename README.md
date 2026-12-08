<div align="center">

# 🏛️ 广东东软学院 · 3D 实景校园沙盘
### Guangdong Neusoft Institute (NUIT) — Interactive 3D Campus Sandbox

[![Version](https://img.shields.io/badge/release-v1.1.0-1a232e?style=flat-square)](https://github.com/qiyuechen0929/nuit-3d-campus-sandbox/releases/tag/v1.1.0)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-chenqiyue.kdns.fr-0f62fe?style=flat-square&logo=googlechrome&logoColor=white)](https://chenqiyue.kdns.fr)
[![Powered by](https://img.shields.io/badge/Powered%20by-Gemini%204%20Neno-4285F4?style=flat-square&logo=googlegemini&logoColor=white)](https://github.com/Kyrie11123/city-sandbox)
[![Skill](https://img.shields.io/badge/Agent%20Skill-city--sandbox-6e40c9?style=flat-square&logo=github&logoColor=white)](https://github.com/Kyrie11123/city-sandbox)
[![Blender](https://img.shields.io/badge/Blender-5.0-E87D0D?style=flat-square&logo=blender&logoColor=white)](https://www.blender.org/)
[![Three.js](https://img.shields.io/badge/Three.js-WebGL%20%2F%20glTF%202.0-000000?style=flat-square&logo=threedotjs&logoColor=white)](https://threejs.org/)
[![License](https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square)](./LICENSE)

**基于真实 OpenStreetMap 地理轮廓、17/18 级 Esri 高清卫星底图、官方 4K 航拍与 75 处校园 VR 实景，使用 Blender 5.0 逐栋 1:1 精雕构建的广东东软学院全校区交互式三维数字孪生沙盘。**

🌐 **在线立即体验（国内 / 海外均已接入全球边缘加速）**：**[https://chenqiyue.kdns.fr](https://chenqiyue.kdns.fr)**

</div>

---

## 🎮 v1.1.0 全新互动玩法实机画廊

| 冰蓝光学目镜角色 & 漫步系统 | 彩虹球场 NBA 2K 风格投篮（3D 抛物线辅助） |
| :---: | :---: |
| ![冰蓝光学目镜角色](./docs/screenshots/v11_01_ice_visor_avatar.png) | ![彩虹球场投篮](./docs/screenshots/v11_02_basketball_game.png) |

| 大疆风格高速 FPV 无人机航拍 | 岭南阵雨天气 · 隐藏彩蛋 · GTA 雷达 |
| :---: | :---: |
| ![FPV无人机航拍](./docs/screenshots/v11_03_fpv_drone.png) | ![阵雨与彩蛋雷达](./docs/screenshots/v11_04_rain_badge_radar.png) |

---

## ✨ 实机渲染画廊 (Showcase)

| 全校本部鸟瞰全景 | 东南门校名墙 & D座大钟楼 |
| :---: | :---: |
| ![全校本部鸟瞰全景](./docs/screenshots/01-campus-overview.png) | ![东南门校名墙 & D座大钟楼](./docs/screenshots/02-southeast-gate-clocktower.png) |

| 图书馆正面 1:1 精雕 | 体育馆列柱廊 1:1 精雕 |
| :---: | :---: |
| ![图书馆正面](./docs/screenshots/03-library-front.png) | ![体育馆正面](./docs/screenshots/04-gymnasium-front.png) |

| 400m 操场三尖峰看台 & 条纹足球场 | A/B 座临湖 5 片彩虹篮球场 |
| :---: | :---: |
| ![400m 操场看台](./docs/screenshots/05-stadium-grandstand.png) | ![5片彩虹篮球场](./docs/screenshots/06-rainbow-basketball-courts.png) |

| 行政楼全景玻璃圆厅 & 敞开角塔 | 东软小镇 1–26 栋分区实景配色 |
| :---: | :---: |
| ![行政楼](./docs/screenshots/07-administration-building.png) | ![东软小镇](./docs/screenshots/08-neusoft-town-realcolor.png) |

| 佛山地铁 3 号线 · 南海大学城站 | 创业 18MALL 圆形玻璃圆馆 |
| :---: | :---: |
| ![南海大学城地铁站](./docs/screenshots/09-metro-line3-station.png) | ![创业 18MALL](./docs/screenshots/10-18mall-rotunda.png) |

---

## 🌟 核心亮点

- **🎯 全校区实景覆盖（82 栋建筑 + 完整运动与水系地貌）**：涵盖校本部（A–P 座教学楼与宿舍、图书馆、体育馆、400m 田径场、5 片彩虹篮球场、行政楼、东南门、鹭湖/黄洞径水库）以及东侧 **东软小镇 1–26 栋、东软学一食堂、东软小镇新大门、创业 18MALL、IT 创业园、佛山地铁 3 号线南海大学城站**。
- **🧩 Blender `.blend` 与 Web 100% 同源**：全部 **30 张高清建筑立面、招牌、球场标线、条纹草坪与 17/18 级卫星底图** 均在 Blender 材质节点内绑定精确 UV 并执行 `pack_all()` 打包进 `.blend` 工程，Web 端直接原样渲染导出的 `.glb`，打开 Blender 材质预览与网页画面完全一致。
- **🏛️ 建筑展览馆级 UI 设计**：暖象牙纸面悬浮卡片、无滚动条 12 处全校导览目录、底置极简胶囊控制台，支持 **白昼 / 暮色 / 夜幕** 三时段大气光照、动态云层天空盒、湖面波光、平滑相机飞行与自动环绕漫游。
- **🎮 全新 v1.1.0 沉浸互动体验**：新增 **GTA 风格第三/第一人称漫步（冰蓝光学目镜动捕角色）**、**彩虹球场投篮 & 足球场射门小游戏**、**大疆风格 58 m/s 高速 FPV 无人机**、**12 枚全校隐藏彩蛋**、**GTA 左下角实时小地图雷达**、**晴/岭南阵雨/落花动态天气**、**6 段电影级宣传片运镜**、**真·全校共享 3D 许愿灯（云端 API）**、**零外链 Web Audio 空间音效 & Lo-Fi 校园电台**、**明信片拍照模式** 与 **手机端多点触控虚拟摇杆适配**。
- **⚡ 双形态交付（离线单文件 + 云端秒开）**：
  - **离线版**：单个 `.html` 文件双击即开（`file://` 协议零外网依赖，内嵌 Three.js 与 `.glb`）。
  - **云端版**：拆包二进制 `.glb` + 9 级 `gzip_static` 预压缩（模型仅 **2.40 MB**）+ HTTP/2 & HTTP/3 + Cloudflare 全球边缘缓存，国内外均可稳定高速访问。

---

## 🗺️ 全校 12 处核心导览场景一览

| 编号 | 导览地标 | 所属片区 | 1:1 实景复刻要点 |
| :---: | :--- | :---: | :--- |
| `01` | **东南门校名墙 · D 座钟楼** | 东南门 | 2.35m 暖青灰文化石矮墙「广东东软学院」、4 盏草坪地灯、红砖步道、大榕树冠、三柱石砖平顶门廊岗亭；D 座钟楼配竖向天蓝「创新 融合 进取」条幅、纯白钟室与方框钟面、`DELPHI` 门头 |
| `02` | **H 座临湖钟楼 · J5 座** | 校本部 | H 座（`HTML` 门头 + 临湖无表盘开放式百叶塔楼）；J5 座 11 层高层公寓 + 底层「学四饭堂」石砖门厅 |
| `03` | **A 座 / B 座 · 5 片彩虹篮球场** | 临湖区 | A/B 座白墙+蓝灰腰线+绿玻璃立面；5 片东西向全场南北并排彩虹几何彩绘篮球场、白色标准标线、10 座 3D 篮球架与 6 根高杆灯 |
| `04` | **图书馆** | 校本部 | 面向西北 400m 红跑道的 38m 斜向主入口，实心暖石砖双翼、金色繁体「圖 書 館」、12 扇内凹方窗、双石砖门厅柱三开间、白色雨棚、左右坡道护墙与右侧蓝玻璃楼梯塔 |
| `05` | **C 座教学楼（C++）** | 教学区 | 标志性斜切顶暖石砖圆柱鼓楼、暖石砖壁柱+深炭灰窗间墙主立面 |
| `06` | **400m 田径场 · 三尖峰看台** | 运动区 | 8 级蓝色阶梯看台、双通道、红横幅、「精勤博学 学以致用」深灰背墙、细白柱敞开棚顶、三尖峰白色张拉膜与桅杆、4 座高杆灯塔、深浅绿条纹草坪与南北 2 座 3D 白色足球门 |
| `07` | **体育馆** | 运动区 | 7 根浅色圆柱列柱廊、内凹通高蓝玻璃幕墙、石砖角柱、上檐银色「体 育 馆」与 9 扇小方窗 |
| `08` | **行政楼 · 附楼** | 校务区 | 2 层暖米白墙+蓝双腰线+绿玻璃+深炭灰瓦坡顶、二层半圆悬挑全景绿玻璃圆厅与底层车行门廊、西侧四柱尖顶敞开楼梯角塔 |
| `09` | **E/F 座 · J1–J4 / L / P 座** | 南区 | 暖石砖深灰窗间墙教学楼群、深炭灰坡屋顶，以及 J1–J4 暖石砖壁柱+白阳台+深炭灰竖向空调百叶学生公寓 |
| `10` | **东软小镇 1–26 栋 · 学一食堂** | 东软小镇 | 西片 1–10 栋（浅白墙+深炭灰瓦坡顶）、东片 11–25 栋（浅灰白平顶+珊瑚橘红楼梯间塔楼）、26 栋石砖百叶高层、东软学一食堂（红陶砖+顶白百叶+白色门楼）与东软小镇新大门 |
| `11` | **创业 18MALL · IT 创业园** | 商业区 | 圆形全景玻璃圆馆 + 8 根外柱 + 悬挑白色大圆盘屋顶 + 蓝色「国家级众创空间 创业 18 MALL」顶标 |
| `12` | **南海大学城地铁站** | 交通 | 佛山地铁 3 号线真实地下站地面广场 + 4 座绯红金属门框玻璃出入口雨棚 + 「南海大学城站 F3 37」深灰楣牌 + 绯红立柱配金黄三角 FMETRO 标志 |

---

## 🤖 AI 驱动与制作流程（How It Was Built）

本项目全程由 **Gemini 4 Neno** 自主编排完成，基于开源三维城市沙盘 Agent Skill **[`Kyrie11123/city-sandbox`](https://github.com/Kyrie11123/city-sandbox)** 的工程工作流深度定制与扩展，覆盖了从地理数据采集、实景照片查证、程序化贴图绘制、Blender 5.0 建模打包到 Web 前端渲染与线上全球加速部署的完整闭环：

- **核心驱动模型**：**Gemini 4 Neno**
- **依赖开源 Skill**：[`city-sandbox`](https://github.com/Kyrie11123/city-sandbox)（仓库地址：https://github.com/Kyrie11123/city-sandbox ）

### 完整 5 步自动化制作流水线
1. **地理选区与卫星底图校准**：通过 Overpass API 抓取广东东软学院校本部及东软小镇的 OpenStreetMap 矢量轮廓（82 栋建筑 + 运动场 + 水系 + 路网），下载并拼接 17/18 级 Esri 卫星影像，统一投影至校园中心米制坐标系（原点 `113.0185°E, 23.1395°N`）。
2. **多源实景逐栋查证与纠偏**：结合学校官网 4K 航拍图集、75 处校园 360° VR 全景机位、实拍正面照与 18 级卫星瓦片，逐栋建立真实造型、配色与门头字牌对照台账（见 [`landmarks/campus_photo_ledger.md`](./landmarks/campus_photo_ledger.md)），对图书馆朝向、5 片彩虹篮球场分布、行政楼玻璃圆厅、佛山地铁 3 号线绯红站口、东软小镇分区配色与东南门比例逐一精准纠偏。
3. **程序化高清贴图批量生成**：编写 [`scripts/generate_campus_textures.ps1`](./scripts/generate_campus_textures.ps1) 自动生成 28 张高清石砖、门窗、屋顶、场馆标线与招牌贴图（含 `圖 書 館`、`体 育 馆`、`精勤博学 学以致用`、`广东东软学院`、`创新融合进取`、`南海大学城站 F3 37`、`东软学一食堂`、`创业 18 MALL` 等）。
4. **Blender 5.0 全自动精雕与 100% 同源打包**：通过 [`scripts/build_gdnst_campus.py`](./scripts/build_gdnst_campus.py) 调用 Blender 5.0 Python API (`bpy` / `bmesh`) 逐栋构建建筑几何体、屋顶、列柱廊、看台与精确 UV，调用 `pack_all()` 将全部 **30 张贴图** 打包进 `广东东软学院_3D校园.blend` 并导出 glTF 2.0 (`.glb`)，保证 Blender 工程与网页画面 100% 一致。
5. **交互前端构建与双形态交付**：基于 Three.js 打造无滚动条浅色建筑展览馆前端，同时产出**离线双击单文件版**与**云端 9 级 `gzip_static` 拆包版**，自动部署至阿里云 ECS + Nginx HTTP/2 + Let's Encrypt ECC + Cloudflare 全球边缘加速节点，实现国内外秒开。

---

## 🛠️ 技术栈与全链路架构

```mermaid
flowchart LR
    A["OpenStreetMap<br/>真实地理矢量 (82 栋)"] --> C["Blender 5.0 Python API<br/>程序化建筑精雕 + 精确 UV"]
    B["Esri z17/z18 卫星图<br/>+ 30 张程序化建筑贴图"] --> C
    C --> D["广东东软学院_3D校园.blend<br/>(pack_all 30 张贴图 · 3.33 MB)"]
    C --> E["gdnst_campus.glb<br/>(glTF 2.0 · 5.69 MB)"]
    E --> F["离线双击单文件 HTML<br/>(file:// 零依赖 · 9.10 MB)"]
    E --> G["云端拆包预压缩版<br/>(gzip_static · 2.40 MB)"]
    G --> H["Aliyun ECS + Nginx HTTP/2<br/>+ Let's Encrypt ECC + Cloudflare CDN"]
```

| 层级 | 技术选型 | 说明 |
| :--- | :--- | :--- |
| **地理与底图数据** | OpenStreetMap (ODbL) + Esri World Imagery (z17/z18) | WGS84 转本地米制平面坐标（原点 `113.0185°E, 23.1395°N`） |
| **程序化贴图引擎** | PowerShell `System.Drawing` (`generate_campus_textures.ps1`) | 自动生成 28 张高清石砖、门窗、校牌、球场标线、条纹草坪与屋顶纹理 |
| **三维建模与打包** | **Blender 5.0** + `bpy` / `bmesh` (`build_gdnst_campus.py`) | 8 大场景集合管理、建筑精雕、盒投影/精确平面 UV、`pack_all()` 打包与 glTF 2.0 导出 |
| **前端三维渲染** | **Three.js** + `OrbitControls` + `GLTFLoader` + GLSL Shader | PCFSoftShadowMap 阴影、ACESFilmic 色调映射、动态 FBM 云层天空盒、昼/暮/夜三模式平滑切换 |
| **线上部署与加速** | Ubuntu + **Nginx** + `sslh` + `acme.sh` + **Cloudflare CDN** | HTTP/2 + HTTP/3 + Full (Strict) TLS + `gzip_static` 预压缩 + `/assets/*` 30 天全球边缘缓存 |

---

## 🚀 本地运行与二次开发

### 1. 直接体验（无需任何环境）
- **在线访问**：打开 [https://chenqiyue.kdns.fr](https://chenqiyue.kdns.fr)
- **离线打开**：在 [Releases v1.1.0](https://github.com/qiyuechen0929/nuit-3d-campus-sandbox/releases/tag/v1.1.0) 下载 `广东东软学院_3D校园沙盘.html`，双击用任意现代浏览器（Edge / Chrome / Firefox）即可离线流畅漫游。
- **Blender 编辑**：使用 **Blender 5.0+** 打开 `models/广东东软学院_3D校园.blend`，切换至「材质预览（Material Preview）」或「渲染视图（Rendered）」即可看到与网页 100% 一致的全部建筑与贴图。

### 2. 从源码一键重建全部贴图、`.blend` 与网页
**环境要求**：Windows（PowerShell 5.1+）、Python 3.10+、Blender 5.0+。

```powershell
# 1. 克隆仓库
git clone https://github.com/qiyuechen0929/nuit-3d-campus-sandbox.git
cd nuit-3d-campus-sandbox

# 2. 生成全部程序化建筑立面、招牌与场地贴图 (textures/*.jpg)
powershell -ExecutionPolicy Bypass -File scripts/generate_campus_textures.ps1

# 3. 运行 Blender 5.0 无头构建：生成打包 .blend 并导出 .glb
& "C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" --background --python scripts/build_gdnst_campus.py -- --skip-render

# 4. 生成离线双击单文件 HTML (web/gdnst_campus_sandbox.html)
python scripts/build_gdnst_html.py

# 5. （可选）生成云端拆包 + 9 级 gzip 预压缩部署包 (web_deploy/)
python scripts/build_web_deploy.py
```

---

## 📁 项目目录结构

```text
nuit-3d-campus-sandbox/
├── README.md                          # 项目主文档
├── CHANGELOG.md                       # 版本变更日志 (v1.0.0)
├── LICENSE                            # MIT 开源协议
├── data/
│   └── osm/gdnst_campus_raw.json      # OpenStreetMap 校园原始地理数据
├── deploy/
│   └── nginx.chenqiyue.kdns.fr.conf   # 生产级 Nginx HTTP/2 + gzip_static 配置
├── docs/
│   └── screenshots/                   # 10 张全校高清实机渲染展示图
├── landmarks/
│   └── campus_photo_ledger.md         # 建筑—实景对照核查台账
├── models/
│   └── 广东东软学院_3D校园.blend       # 可编辑 Blender 5.0 工程（已内置打包全部 30 张贴图）
├── scripts/
│   ├── generate_campus_textures.ps1   # 程序化 PBR 建筑/招牌/场地贴图生成器
│   ├── build_gdnst_campus.py          # Blender 5.0 全校三维建模与 glTF 导出主脚本
│   ├── build_gdnst_html.py            # 离线单文件交互网页打包脚本
│   └── build_web_deploy.py            # 云端拆包 + gzip_static 预压缩构建脚本
├── textures/                          # 28 张程序化建筑立面、招牌、球场与屋顶贴图
└── web/
    ├── 广东东软学院_3D校园沙盘.html    # 离线双击单文件版 3D 沙盘
    ├── assets/gdnst_campus.glb        # 导出的 glTF 2.0 全校三维模型
    └── vendor/                        # 本地化 Three.js / OrbitControls / GLTFLoader
```

---

## 📦 版本介绍 — `v1.0.0` (2026-12-07)

`v1.0.0` 是本项目的首个完整生产级版本，历时多轮对照实拍、官网 4K 航拍与 75 处校园 VR 全景逐栋校准打磨而成：
- ✅ 完成校本部 + 东软小镇 + 18MALL + 地铁站共 **82 栋建筑** 及运动/水系场景的完整构建；
- ✅ 图书馆、体育馆、操场看台、5 片彩虹篮球场、东南门、D/H 双钟楼、行政楼、东软学一食堂、创业 18MALL、南海大学城地铁站均实现 1:1 特征精雕；
- ✅ 实现 **Blender `.blend` 与 Web `.html` 100% 材质同源**（30 张贴图全内置打包）；
- ✅ 上线公网生产站点 **[https://chenqiyue.kdns.fr](https://chenqiyue.kdns.fr)**，全球边缘加速实测 0.3s 极速加载。

更多细节请参阅 [CHANGELOG.md](./CHANGELOG.md)。

---

## 🗺️ 后续规划 (Roadmap)

- [ ] 支持第一人称校园步行漫游模式（WASD + 视角碰撞）
- [ ] 增加校内路网寻路导航（如“东南门 → 图书馆 / 体育馆”路线高亮）
- [ ] 为夜间模式补充更多路灯、球场泛光灯与建筑立面泛光细节
- [ ] 增加移动端触控双指缩放与竖屏自适应导览抽屉

---

## 📄 数据声明与开源协议

- 地理矢量底图数据来自 [OpenStreetMap](https://www.openstreetmap.org/copyright)（遵循 ODbL 协议）；卫星底图影像归属于 Esri World Imagery。
- 本项目所有建模脚本、贴图生成器、前端交互代码与自建三维模型均采用 **[MIT License](./LICENSE)** 开源，欢迎校友及三维可视化爱好者 Star、Fork 与二次创作！
