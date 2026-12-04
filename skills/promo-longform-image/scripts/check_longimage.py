#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""宣传长图通用校验 / 导出。

不依赖任何行业内容、固定章节数或第三方库：
  python3 check_longimage.py --file 宣传长图.html --width 794
  python3 check_longimage.py --file 宣传长图.html --width 794 --chapters 7 --png 长图@2x.png

默认只做校验，不产出文件；显式给 --png 才导出 2 倍高清图。
"""
import argparse
import html as html_mod
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LEGACY_PATTERNS = [
    (r"@page", "残留打印分页规则"),
    (r'class="page[ "]', "残留 A4 页面容器"),
    (r"正面|反面|承上页|接反面|承接正面", "残留双面表述"),
    (r"data-side|__SIDE__", "残留正反双页开关"),
]

INJECT = """<script>
window.addEventListener('load',function(){
  var l=document.querySelector('%(container)s');
  if(!l){document.body.setAttribute('data-metrics',JSON.stringify({error:'container not found'}));return;}
  var imgs=[].slice.call(document.images);
  var broken=imgs.filter(function(i){return !i.complete||i.naturalWidth===0})
                 .map(function(i){return i.getAttribute('src')});
  var over=[].slice.call(l.querySelectorAll('*'))
              .filter(function(e){return e.getBoundingClientRect().right>%(limit).1f}).length;
  document.body.setAttribute('data-metrics',JSON.stringify(
    {h:l.offsetHeight,over:over,imgs:imgs.length,broken:broken}));
});
</script>"""


def find_chrome(cli):
    if cli:
        return cli
    if os.path.exists(DEFAULT_CHROME):
        return DEFAULT_CHROME
    for name in ("google-chrome", "chromium", "chromium-browser"):
        p = subprocess.run(["which", name], capture_output=True, text=True)
        if p.returncode == 0 and p.stdout.strip():
            return p.stdout.strip()
    sys.exit("找不到 Chrome，用 --chrome 指定路径")


def pick_file(cli):
    if cli:
        p = Path(cli).expanduser().resolve()
        if not p.exists():
            sys.exit("文件不存在: %s" % p)
        return p
    cands = [p for p in Path.cwd().glob("*.html")
             if not p.name.startswith(".") and not p.name.endswith(".check.html")]
    if len(cands) != 1:
        sys.exit("请用 --file 指定 HTML（当前目录匹配到 %d 个）" % len(cands))
    return cands[0].resolve()


def static_check(path, src, chapters, num_regex, warn_only_alt):
    errs, warns = [], []

    for rel in re.findall(r'src="([^"]+)"', src):
        if rel.startswith(("http://", "https://", "data:", "//")):
            continue
        if not (path.parent / rel).exists():
            errs.append("素材缺失: " + rel)

    nums = re.findall(num_regex, src)
    if nums:
        expected = ["%02d" % i for i in range(1, len(nums) + 1)]
        if nums != expected:
            errs.append("章节编号不连续: %s（期望 %s）" % (nums, expected))
        if chapters and len(nums) != chapters:
            errs.append("章节数 %d 与 --chapters %d 不符" % (len(nums), chapters))
    else:
        warns.append("未按 %s 找到编号，跳过连续性检查" % num_regex)

    for pat, msg in LEGACY_PATTERNS:
        if re.search(pat, src):
            errs.append(msg)

    missing_alt = [t for t in re.findall(r"<img\b[^>]*>", src) if "alt=" not in t]
    if missing_alt:
        msg = "%d 张图片缺 alt" % len(missing_alt)
        (warns if warn_only_alt else errs).append(msg)

    return errs, warns, nums


def render_check(path, src, chrome, width, container, min_h, max_h):
    limit = width + 0.5
    inject = INJECT % {"container": container, "limit": limit}
    tmp = path.parent / ("." + path.stem + ".check.html")
    try:
        tmp.write_text(src.replace("</body>", inject + "</body>"), encoding="utf-8")
        out = subprocess.run(
            [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--window-size=%d,1200" % width, "--virtual-time-budget=4000",
             "--dump-dom", "file://" + str(tmp)],
            capture_output=True, text=True, timeout=90,
        ).stdout
    finally:
        tmp.unlink(missing_ok=True)

    m = re.search(r'data-metrics="([^"]+)"', out)
    if not m:
        return None, ["渲染检查未取到指标（Chrome 未加载或容器选择器不匹配）"]
    data = json.loads(html_mod.unescape(m.group(1)))
    if data.get("error"):
        return data, ["容器未找到: " + container]

    errs = []
    if data["over"] > 0:
        errs.append("存在 %d 个横向溢出元素" % data["over"])
    if data["broken"]:
        errs.append("图片未加载: " + str(data["broken"]))
    if not (min_h < data["h"] < max_h):
        errs.append("高度异常: %d px（合理区间 %d–%d）" % (data["h"], min_h, max_h))
    return data, errs


def export_png(path, chrome, width, height, out):
    out = Path(out).expanduser().resolve()
    subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--window-size=%d,%d" % (width, height),
         "--force-device-scale-factor=2", "--screenshot=" + str(out),
         "--virtual-time-budget=4000", "file://" + str(path)],
        capture_output=True, timeout=120,
    )
    if not out.exists() or out.stat().st_size == 0:
        sys.exit("PNG 未生成: %s" % out)
    return out


def main():
    ap = argparse.ArgumentParser(description="宣传长图静态 + 渲染校验，可选 2x 导出")
    ap.add_argument("--file", help="HTML 源文件；省略时取当前目录唯一的 .html")
    ap.add_argument("--width", type=int, default=794, help="画布宽度，默认 794")
    ap.add_argument("--chapters", type=int, help="期望章节数；省略则按最大编号自动推断")
    ap.add_argument("--num-regex", default=r"<em>(\d{2})</em>", help="章节编号提取正则")
    ap.add_argument("--container", default=".long", help="长图容器选择器，默认 .long")
    ap.add_argument("--chrome", help="Chrome 可执行文件路径")
    ap.add_argument("--png", help="显式导出 2 倍高清 PNG 到该路径")
    ap.add_argument("--skip-render", action="store_true", help="只做静态检查")
    ap.add_argument("--min-height", type=int, default=1500)
    ap.add_argument("--max-height", type=int, default=6000)
    ap.add_argument("--allow-missing-alt", action="store_true", help="缺 alt 只警告不报错")
    args = ap.parse_args()

    path = pick_file(args.file)
    src = path.read_text(encoding="utf-8")

    errs, warns, nums = static_check(
        path, src, args.chapters, args.num_regex, args.allow_missing_alt)
    print("静态检查：%s，素材引用 %d 处，章节编号 %d 个" %
          (path.name, len(re.findall(r'src="([^"]+)"', src)), len(nums)))
    for w in warns:
        print("  ! " + w)
    if errs:
        for e in errs:
            print("  x " + e)
        sys.exit(1)
    print("  ✓ 通过：素材齐全、编号连续、无分页/双面残留")

    if args.skip_render:
        return

    chrome = find_chrome(args.chrome)
    data, render_errs = render_check(
        path, src, chrome, args.width, args.container,
        args.min_height, args.max_height)
    if data:
        print("渲染检查：高度 %s px，图片 %s 张，横向溢出 %s 个" %
              (data.get("h"), data.get("imgs"), data.get("over")))
    if render_errs:
        for e in render_errs:
            print("  x " + e)
        sys.exit(1)
    print("  ✓ 通过：高度合理、无横向溢出、图片全部加载")

    if args.png:
        out = export_png(path, chrome, args.width, data["h"], args.png)
        print("PNG  %s  (%d×%d)" % (out, args.width * 2, data["h"] * 2))
    else:
        print("(未导出图片；需要时加 --png 路径)")


if __name__ == "__main__":
    main()
