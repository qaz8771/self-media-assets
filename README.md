# 自媒体排版工具 · 单功能版

本仓库只实现一个功能：**用户提供内容 → 排版生成多图文件 + 无 BGM 视频（保留排版格式）**。

## 功能流程

```
用户提供内容(JSON)
      │
      ▼
generate_cards.py  ── 按「视觉标准」排版 ──▶  多图文件(PNG 四联图)
      │
      ▼
img2video.py  ── 多图合成 ──▶  无 BGM 视频(MP4)
```

## 目录结构

```
xiaohongshu-tuwen-studio/
├── SKILL.md              # 功能说明（WorkBuddy 技能定义）
├── README.md             # 技能使用说明
├── references/
│   └── 视觉标准.md        # 排版格式标准（亮橙→珊瑚红 / 四联图 / 标点换行等）
├── scripts/
│   ├── generate_cards.py # 内容 → 多图(PNG)
│   └── img2video.py      # 多图 → 无 BGM 视频(MP4)
└── templates/
    └── day1.example.json # 内容输入示例
```

## 用法

1. 按 `templates/day1.example.json` 的格式准备好内容（标题/观点/要点/金句）。
2. 生成多图：
   ```bash
   python xiaohongshu-tuwen-studio/scripts/generate_cards.py --input 你的内容.json --out 输出目录 --day 1
   ```
3. 多图合成无 BGM 视频：
   ```bash
   python xiaohongshu-tuwen-studio/scripts/img2video.py 输出目录
   ```

> 注：脚本依赖 WorkBuddy 环境及相关图像/视频生成能力。本仓库仅保留“排版生成多图 + 无 BGM 视频”这一功能的实现与排版格式，不含任何内容素材。
