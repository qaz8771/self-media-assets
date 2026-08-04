# xiaohongshu-tuwen-studio（小红书图文生产标准技能）v2.0.0

按统一视觉模板批量生成「封面/观点/要点/金句」四联图 + 无声视频的内容生产技能。
每期内容一个独立文件夹，内含 `多图/`（小红书直接发）和 `无声视频/`（抖音剪映配 BGM）。

## 安装位置

- **WorkBuddy / Claude Code 用户级技能目录**：`~/.workbuddy/skills/xiaohongshu-tuwen-studio/`（整个文件夹拷入即可）
- Claude Code：`~/.claude/skills/xiaohongshu-tuwen-studio/`

## 目录结构

```
xiaohongshu-tuwen-studio/
├── SKILL.md                     # 执行标准（视觉模板/排版硬规则/铁律/生成流程）
├── scripts/
│   ├── generate_cards.py        # 一键生成器：JSON → 每期文件夹（多图+无声视频）
│   └── img2video.py             # 单期补视频：多图/4张 → 无声视频/<期名>.mp4
├── templates/
│   └── day1.example.json        # 数据模板示例
└── references/
    └── 视觉标准.md              # 配色演进/布局参数/踩坑记录
```

## 快速开始

```bash
# 1. 依赖（仅一次）
pip install Pillow imageio-ffmpeg

# 2. 一键生成（图文+无声视频）
python scripts/generate_cards.py --input templates/day1.example.json --out <输出根目录> --video

# 3. 单期补视频（已有多图时）
python scripts/img2video.py --dir "<期文件夹路径>"
```

## 输入 JSON 格式

```json
[
  {"tag": "人性真相", "title": "蠢人和聪明人", "sub": "区别就藏在这3个细节里",
   "view": ["蠢人的小聪明，用在坑人上", "聪明人的智慧，用在共赢上"],
   "points": ["见不得别人好", "背后捅刀子", "一点小利勾出恶", "成全别人也成全自己", "永远把蛋糕做大", "不占眼前小便宜"],
   "jinq": ["远离小聪明", "靠近大智慧"]}
]
```

## 输出结构

```
<输出根目录>/
└── 蠢人和聪明人/            ← 每期一个独立文件夹（以标题命名）
    ├── 多图/                ← 01封面 02观点 03要点 04金句（小红书直接发）
    └── 无声视频/            ← <期标题>.mp4 9:16 无音轨（剪映配BGM）
```

## 视觉标准（定版勿改）

- 画布 1242×1660（3:4）｜亮橙→珊瑚红渐变｜白字+金黄装饰+四角金线
- 排版：标点断行、实际渲染像素居中、要点行距 100px、金句永远末页
- 完整规范见 `references/视觉标准.md` 与 `SKILL.md`

## 变更记录

- **v2.0.0**：输出结构改为「每期独立文件夹 + 多图/ + 无声视频/」；generate_cards 新增 `--video`；img2video 新增 `--dir` 模式
- **v1.0.0**：四联图模板定版（V5.6 视觉标准固化）
