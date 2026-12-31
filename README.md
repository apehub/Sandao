# 小侠刘三刀 · 战斗原型

黑白极简武侠 · 左右双键读招格斗。当前可玩版本：`game/Sandao_Feel.html`（双击即玩，无需服务器）。

## 目录

```
game/                 可玩产物，全部自包含单文件 HTML
  Sandao_Feel.html      当前版本《手感》—— OFDP2 机制还原 + 真实采样音效
  Sandao_MoDou.html     上一版《墨斗》
  Sandao_DuiZhao.html   《见招》
  Sandao_Combo_C.html   《连击 C》
  Sandao_Impact_V2.html 《冲击 V2》
src/                  当前版本源码
  core/feel-core.js     战斗逻辑（200Hz 固定步长，纯逻辑，无 DOM / 时钟 / Math.random）
  view/feel-view.js     表现层（姿势、特效、HUD），只读 Feel 状态，不做玩法决策
  audio/feel-sfx.js     采样音效层，在逻辑事件上触发
  shared/fight.js       绘图与合成音原语（继承自《墨斗》，不改）
  shared/scene.js       粒子原语
  page/feel.html        页面骨架
assets/
  sprites/sandao_base.json   28 片基础精灵（WebP data URL）
  characters/                刘三刀极简线条人 V2-2 原图，打包时切出 8 片身体部件
  audio/                     14 个采样音效（不入库，见下）
tools/
  pack.py                    打包：src + assets → game/Sandao_Feel.html
  tests/audit.cjs            12 项逻辑审计（Node vm，无浏览器）
  tests/check.cjs            浏览器冒烟测试（Node vm 沙箱；--paint 出截图）
  tests/contact.cjs          像素级接触测量（@napi-rs/canvas）
  audio/extract_sfx.py       从 OFDP2 安装目录提取 AudioClip
  audio/prepare.py           裁剪 / 归一化音效
  research/read_cil.py       读 OFDP2 的 CIL（机制研究用）
  research/dash_stats.py     从视频逐帧测冲刺位移（校准用）
archive/              历史 Demo 源码与一次性探索脚本，只读
docs/                 世界观、人物、玩法设计、OFDP2 机制清单
art/ images/          美术资产
```

## 构建

```bash
python tools/pack.py          # → game/Sandao_Feel.html
```

依赖：Python 3.10+、`numpy`、`opencv-python`、`Pillow`。打包脚本会先在 `.workbuddy/arena_lib/` 找这三个库（本机侧载位置），找不到则用系统环境。

## 测试

```bash
cd tools
npm install                   # @napi-rs/canvas, playwright-core
node tests/audit.cjs          # 逻辑：盲按必败、确定性、无预缓存、halt 启停、失误分类
node tests/check.cjs          # 浏览器沙箱：回放一致性 30/60/120/144Hz × 1.0/0.8×、音效解码、UI 事件
node tests/check.cjs --paint  # 同上 + 出截图到 tests/out/
node tests/contact.cjs        # 像素：每次命中玩家与敌人轮廓必须重叠
```

三项全过才能提交。`audit.cjs` 的"盲按 100/140/170/200/230ms 全部失败"是手感的底线——它保证乱按不能通关。

## 音效

`assets/audio/` 不入库：这 14 个片段提取自《One Finger Death Punch 2》，是参考素材，不可再分发。本机重建：

```bash
pip install UnityPy
python tools/audio/extract_sfx.py "D:/SteamLibrary/steamapps/common/One Finger Death Punch 2"
python tools/audio/prepare.py norm player_hit_ball flick splat_2
python tools/audio/prepare.py trim 0.2
python tools/audio/prepare.py trim 100ms yell_1 miss
```

没有音效时 `pack.py` 会在 `assert p.exists()` 处停下——这是故意的，防止打出一个哑巴版本。要临时跳过，把 `pack.py` 里 `sfx_map` 注释掉即可。

## 设计约束

- 玩家始终是刘三刀（16 岁）；"三刀"是绰号，拳腿头槌刀都行
- 左右双键是唯一战斗输入，不加第三个功能键
- 黑白美术，留白背景
- 不复制 OFDP2 的动画 / 关卡 / 代码，只实现机制；每条规则在 `docs/OFDP2战斗机制清单.md` 有 CIL 证据
- 不覆盖 `game/` 下的历史基准 HTML；改当前版本改 `src/`，重新打包

## 相关文档

- `docs/OFDP2战斗机制清单.md` — 原作机制逐条逆向，含视频实测校准
- `docs/小侠刘三刀-玩法与视角设计_v1.md` — 玩法定位
- `docs/10-Demo关卡策划.md` — 关卡设计
