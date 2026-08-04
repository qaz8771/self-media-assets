# -*- coding: utf-8 -*-
"""图文转视频：4张金句卡 → 9:16 视频（每张4秒），供抖音发布配BGM

用法（两种模式）：
1. 指定图片：python img2video.py --imgs "a.png,b.png,c.png,d.png" --out out.mp4 [--secs 4]
2. 指定期文件夹：python img2video.py --dir "蠢人和聪明人" [--secs 4]
   → 自动读取 多图/ 下 01封面~04金句，生成 无声视频/<期标题>.mp4
"""
import argparse, os, subprocess, sys
import imageio_ffmpeg


def make_video(imgs, out_mp4, secs):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    print("ffmpeg:", ffmpeg)
    for p in imgs:
        assert os.path.exists(p), f"图片不存在: {p}"
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)

    list_path = os.path.join(os.path.dirname(out_mp4), "_concat.txt")
    with open(list_path, "w", encoding="utf-8") as f:
        for p in imgs:
            f.write(f"file '{os.path.abspath(p)}'\n")
            f.write(f"duration {secs}\n")
    with open(list_path, "a", encoding="utf-8") as f:
        f.write(f"file '{os.path.abspath(imgs[-1])}'\n")

    vf = "scale=-2:1920,crop=1080:1920:(iw-1080)/2:0,format=yuv420p,fps=30"
    cmd = [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_path,
           "-vf", vf, "-c:v", "libx264", "-crf", "20", "-preset", "medium",
           "-an", out_mp4]
    print("运行:", " ".join(cmd[:6]), "...")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    os.remove(list_path)
    if r.returncode != 0:
        print("失败:", r.stderr[-600:])
        return False
    size = os.path.getsize(out_mp4)
    print(f"成功: {out_mp4} ({size/1024:.0f} KB)")
    probe = subprocess.run([ffmpeg, "-i", out_mp4], capture_output=True, text=True, encoding="utf-8")
    for line in probe.stderr.splitlines():
        if "Duration" in line:
            print("时长:", line.strip())
            break
    return True


def from_dir(folder, secs):
    """期文件夹模式：多图/ 4张 → 无声视频/<期名>.mp4"""
    img_dir = os.path.join(folder, "多图")
    vid_dir = os.path.join(folder, "无声视频")
    if not os.path.isdir(img_dir):
        print(f"未找到 {img_dir}")
        sys.exit(1)
    pngs = [f for f in os.listdir(img_dir) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
    pngs.sort()  # 01封面 < 02观点 < 03要点 < 04金句（数字前缀排序）
    imgs = [os.path.join(img_dir, f) for f in pngs]
    out = os.path.join(vid_dir, os.path.basename(os.path.normpath(folder)) + ".mp4")
    print(f"多图 {len(imgs)} 张 → {out}")
    make_video(imgs, out, secs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--imgs", help="逗号分隔的图片路径，按顺序")
    ap.add_argument("--out", help="输出mp4路径（--imgs模式）")
    ap.add_argument("--dir", help="期文件夹（多图→无声视频）")
    ap.add_argument("--secs", type=float, default=4.0, help="每张图时长（秒）")
    args = ap.parse_args()

    if args.dir:
        from_dir(args.dir, args.secs)
    elif args.imgs and args.out:
        imgs = [p.strip() for p in args.imgs.split(",")]
        make_video(imgs, args.out, args.secs)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
