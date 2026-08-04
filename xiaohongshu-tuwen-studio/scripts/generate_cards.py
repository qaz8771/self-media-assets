# -*- coding: utf-8 -*-
"""小红书图文四联图生成器（账号模板 V5.6）

用法: python generate_cards.py --input dayN.json --out <根目录> [--video] [--day N]

输出结构（每期一个独立文件夹）：
  <根目录>/
    <期标题>/            ← 如"蠢人和聪明人"
      多图/
        01封面.png 02观点.png 03要点.png 04金句.png
      无声视频/
        <期标题>.mp4     ← 仅 --video 时生成（4张图合成9:16，无音轨）

JSON 格式见 SKILL.md 第五节。
"""
import argparse, json, os, re, subprocess, sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1242, 1660
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
FONT_REG = "C:/Windows/Fonts/msyh.ttc"
BG_TOP = (255, 138, 61)
BG_BOTTOM = (242, 80, 46)
WHITE = (255, 255, 255)
CREAM = (255, 240, 220)
GOLD = (255, 209, 102)
PUNCT = "，、。？！：；"


def new_img():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t),
                                       int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t),
                                       int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)))
    return img, d


def deco(d):
    m, lw = 70, 5
    d.line([(m, m), (m + 90, m)], fill=GOLD, width=lw); d.line([(m, m), (m, m + 90)], fill=GOLD, width=lw)
    d.line([(W - m, m), (W - m - 90, m)], fill=GOLD, width=lw); d.line([(W - m, m), (W - m, m + 90)], fill=GOLD, width=lw)
    d.line([(m, H - m), (m + 90, H - m)], fill=GOLD, width=lw); d.line([(m, H - m), (m, H - m - 90)], fill=GOLD, width=lw)
    d.line([(W - m, H - m), (W - m - 90, H - m)], fill=GOLD, width=lw); d.line([(W - m, H - m), (W - m, H - m - 90)], fill=GOLD, width=lw)
    d.line([(180, 130), (W - 180, 130)], fill=GOLD, width=3)
    d.line([(180, H - 130), (W - 180, H - 130)], fill=GOLD, width=3)


def real_width(text, font):
    tmp = Image.new("RGBA", (3000, 400), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tmp)
    dt.text((50, 50), text, font=font, fill=(255, 255, 255, 255))
    bb = tmp.getbbox()
    return (bb[2] - bb[0]) if bb else 0


def draw_center_real(d, y, text, font, fill):
    tw = real_width(text, font)
    d.text(((W - tw) / 2, y), text, font=font, fill=fill)


def auto_font(text, start=150, max_w=W - 220, bold=True):
    size = start
    while size > 46:
        f = ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)
        if real_width(text, f) <= max_w:
            return f
        size -= 8
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, 46)


def find_cut(text):
    mid = len(text) // 2
    for i in range(mid, -1, -1):
        if text[i] in PUNCT:
            return i + 1
    for i in range(mid, len(text)):
        if text[i] in PUNCT:
            return i + 1
    return mid


def wrap_center_each(d, text, font, fill, y, max_w, line_h):
    """标点断行 + 每行各自居中（中心线=画面中心）"""
    if real_width(text, font) <= max_w:
        draw_center_real(d, y, text, font, fill)
        return y + line_h
    cut = find_cut(text)
    draw_center_real(d, y, text[:cut], font, fill)
    draw_center_real(d, y + line_h, text[cut:], font, fill)
    return y + line_h * 2


def make_cover(tag, title, sub, path):
    img, d = new_img(); deco(d)
    draw_center_real(d, 300, tag, ImageFont.truetype(FONT_BOLD, 44), GOLD)
    f = auto_font(title, 150)
    y = wrap_center_each(d, title, f, WHITE, 620, W - 260, 200)
    draw_center_real(d, y + 90, sub, ImageFont.truetype(FONT_REG, 50), CREAM)
    img.save(path, "PNG")


def make_view(tag, title, lines, path):
    img, d = new_img(); deco(d)
    draw_center_real(d, 240, f"{tag} · 核心观点", ImageFont.truetype(FONT_BOLD, 42), GOLD)
    draw_center_real(d, 420, title, ImageFont.truetype(FONT_BOLD, 84), WHITE)
    y = 780
    for line in lines:
        ff = auto_font(line, 96, W - 300)
        y = wrap_center_each(d, line, ff, WHITE, y, W - 300, 160)
    img.save(path, "PNG")


def make_points(tag, title, points, path):
    img, d = new_img(); deco(d)
    draw_center_real(d, 240, f"{tag} · 扎心要点", ImageFont.truetype(FONT_BOLD, 42), GOLD)
    draw_center_real(d, 380, title, ImageFont.truetype(FONT_BOLD, 72), WHITE)
    mark_font = ImageFont.truetype(FONT_REG, 46)
    txt_font = ImageFont.truetype(FONT_BOLD, 54)
    y = 640
    for p in points:
        d.text((200, y), "◆", font=mark_font, fill=GOLD)
        d.text((280, y - 4), p, font=txt_font, fill=WHITE)
        y += 100  # 行距 100px（定版）
    img.save(path, "PNG")


def make_jinq(tag, lines, path):
    img, d = new_img(); deco(d)
    draw_center_real(d, 260, f"{tag} · 最后一句", ImageFont.truetype(FONT_BOLD, 42), GOLD)
    y = 640
    for line in lines:
        ff = auto_font(line, 130)
        y = wrap_center_each(d, line, ff, WHITE, y, W - 240, 200)
    draw_center_real(d, 1320, "—— 收藏这条，共勉 ——", ImageFont.truetype(FONT_BOLD, 46), GOLD)
    img.save(path, "PNG")


def sanitize_folder(name):
    """标题 → 安全文件夹名（去掉 Windows 非法字符）"""
    s = re.sub(r'[\\/:*?"<>|]', "_", name).strip()
    return s or "未命名期"


def make_video(img_paths, out_mp4, secs=4.0):
    """4张图 → 9:16 无声视频（复用 img2video 逻辑）"""
    try:
        import imageio_ffmpeg
    except ImportError:
        print("  ⚠ 未安装 imageio-ffmpeg，跳过视频生成")
        return False
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    list_path = os.path.join(os.path.dirname(out_mp4), "_concat.txt")
    with open(list_path, "w", encoding="utf-8") as f:
        for p in img_paths:
            f.write(f"file '{os.path.abspath(p)}'\n")
            f.write(f"duration {secs}\n")
    with open(list_path, "a", encoding="utf-8") as f:
        f.write(f"file '{os.path.abspath(img_paths[-1])}'\n")
    vf = "scale=-2:1920,crop=1080:1920:(iw-1080)/2:0,format=yuv420p,fps=30"
    cmd = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_path,
           "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "medium",
           "-an", out_mp4]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    os.remove(list_path)
    if r.returncode != 0:
        print(f"  ⚠ 视频失败: {r.stderr[-200:]}")
        return False
    print(f"  视频: {out_mp4} ({os.path.getsize(out_mp4)/1024:.0f} KB)")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="dayN.json")
    ap.add_argument("--out", required=True, help="输出根目录")
    ap.add_argument("--video", action="store_true", help="出图后自动合成无声视频到 无声视频/ 子目录")
    ap.add_argument("--day", default="1", help="天数（用于日志，不再用于命名）")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    with open(args.input, "r", encoding="utf-8") as f:
        items = json.load(f)

    for idx, c in enumerate(items, 1):
        folder = os.path.join(args.out, sanitize_folder(c["title"]))
        img_dir = os.path.join(folder, "多图")
        vid_dir = os.path.join(folder, "无声视频")
        os.makedirs(img_dir, exist_ok=True)

        imgs = [
            os.path.join(img_dir, "01封面.png"),
            os.path.join(img_dir, "02观点.png"),
            os.path.join(img_dir, "03要点.png"),
            os.path.join(img_dir, "04金句.png"),
        ]
        make_cover(c["tag"], c["title"], c.get("sub", ""), imgs[0])
        make_view(c["tag"], c["title"], c.get("view", []), imgs[1])
        make_points(c["tag"], c["title"], c.get("points", []), imgs[2])
        make_jinq(c["tag"], c.get("jinq", []), imgs[3])

        if args.video:
            make_video(imgs, os.path.join(vid_dir, sanitize_folder(c["title"]) + ".mp4"))

        print(f"[{idx}] 完成: {folder}")

    n = len(items)
    print(f"共 {n} 期 → {n * 4} 张图" + (" + 每期1条无声视频" if args.video else "") + f"，输出到 {args.out}")


if __name__ == "__main__":
    main()
