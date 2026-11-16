#!/usr/bin/env python3
"""中文 docx 字体统一工具（可被任意方案生成脚本复用）。

问题背景
--------
python-docx 的默认模板里，`Heading 1/2/3` 等样式的 `w:rFonts` **同时**带有主题属性
（`w:asciiTheme="majorHAnsi"`、`w:eastAsiaTheme="majorEastAsia"` …）和显式字体名
（`w:ascii="微软雅黑"`、`w:eastAsia="微软雅黑"`）。

OOXML 规定：**主题属性优先于同名的显式字体**。于是同一个标题里
「2.1」这类数字/英文走主题拉丁字体（Calibri），中文走主题东亚字体（宋体），
出现「标题里两种字体」的观感；在 macOS 上装了 Word 但没装微软雅黑时更明显，
因为中文再被替换一次。

字体选择
--------
标题用 **SimHei（黑体）**、正文用 **SimSun（宋体）**：这两个字体 Windows 默认自带、
macOS 版 Word 亦随 Office 提供，且同一字体同时覆盖汉字与数字/英文，不会出现
「数字走一个字体、汉字走另一个字体」的逐字回退。**不要用微软雅黑/PingFang 等
目标机器上可能缺失的字体**——缺失时 Word 会按字符逐字回退（实测同一标题里会出现
Calibri + MS Gothic + Microsoft YaHei 三种字体），这正是标题字体不一致的根因。

做法
----
1. `normalize_document()`：写入时清掉样式与文档默认值里的主题字体属性，
   并把 ascii / hAnsi / eastAsia / cs 设为同一个字体名（中文标题尤其要一致）。
2. `sanitize_docx()`：保存后再扫一遍 docx 包内的 styles/document/header/footer，
   凡残留主题属性一律删除并补齐显式字体名——这一步与 python-docx 版本无关，
   是最后一道保险。
3. `check_docx()`：校验产物是否还有主题属性或标题中英文字体不一致。

用法
----
    from docx_style import normalize_document, sanitize_docx

    doc = Document()
    heading_font, body_font = "SimHei", "SimSun"
    normalize_document(doc, heading_font=heading_font, body_font=body_font)
    ...  # 正常排版，标题用 add_heading 或显式 set_font(run, heading_font)
    doc.save(path)
    sanitize_docx(path, heading_font=heading_font, body_font=body_font)

    # 或命令行
    python3 scripts/docx_style.py --check output/xxx.docx
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

THEME_ATTRS = ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme")
FONT_ATTRS = ("ascii", "hAnsi", "eastAsia", "cs")

# 需要统一字体的样式（段落 + 其链接的字符样式）
HEADING_STYLE_IDS = (
    "Heading1", "Heading2", "Heading3", "Heading4", "Heading5", "Heading6",
    "Heading1Char", "Heading2Char", "Heading3Char", "Heading4Char",
    "Heading5Char", "Heading6Char",
    "Title", "TitleChar", "Subtitle", "SubtitleChar",
    "TOCHeading", "Caption",
)
BODY_STYLE_IDS = (
    "Normal", "ListParagraph", "ListBullet", "ListNumber",
    "Header", "Footer", "TableGrid",
)


# --------------------------------------------------------------------------- #
# 写入期：python-docx 侧
# --------------------------------------------------------------------------- #
def _get_rfonts(rpr):
    """取 rPr 下的 rFonts，没有则按 OOXML 顺序（首位）插入。"""
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    return rfonts


def set_font(target, name: str) -> None:
    """给 Run 或样式（Style.element）统一设置四类字体槽位，并清掉主题属性。"""
    rpr = target.get_or_add_rPr()
    rfonts = _get_rfonts(rpr)
    for attr in THEME_ATTRS:
        key = qn(f"w:{attr}")
        if key in rfonts.attrib:
            del rfonts.attrib[key]
    for attr in FONT_ATTRS:
        rfonts.set(qn(f"w:{attr}"), name)


def _normalize_rpr_element(rpr, name: str) -> None:
    if rpr is None:
        return

    class _Holder:
        def __init__(self, element):
            self._e = element

        def get_or_add_rPr(self):
            return self._e

    set_font(_Holder(rpr), name)


def normalize_document(
    doc: Document,
    heading_font: str = "SimHei",
    body_font: str = "SimSun",
) -> None:
    """在保存前统一字体：文档默认值、样式、以及已有标题段落里的直接格式。"""
    styles_el = doc.styles.element
    dd = styles_el.find(qn("w:docDefaults"))
    if dd is not None:
        rpr_default = dd.find(qn("w:rPrDefault"))
        if rpr_default is not None:
            _normalize_rpr_element(rpr_default.find(qn("w:rPr")), body_font)

    for style in doc.styles:
        sid = style.style_id or ""
        try:
            element = style.element
        except Exception:  # 潜在样式（latent）没有 element
            continue
        if sid in HEADING_STYLE_IDS:
            set_font(element, heading_font)
        elif sid in BODY_STYLE_IDS:
            set_font(element, body_font)

    # 标题段落里若已有直接格式（run.rPr），一并改成标题字体
    for paragraph in doc.paragraphs:
        style_id = paragraph.style.style_id if paragraph.style is not None else ""
        if style_id in HEADING_STYLE_IDS:
            for run in paragraph.runs:
                set_font(run._element, heading_font)


# --------------------------------------------------------------------------- #
# 保存后：XML 级兜底清洗（与 python-docx 版本无关）
# --------------------------------------------------------------------------- #
RFONTS_RE = re.compile(r"<w:rFonts\b[^>]*/>")
ATTR_RE = re.compile(r'w:(ascii|hAnsi|eastAsia|cs|asciiTheme|hAnsiTheme|eastAsiaTheme|cstheme)="([^"]*)"')


def _fix_rfonts_tag(
    tag: str,
    heading_font: str,
    body_font: str,
    is_heading_context: bool,
    force: bool = False,
) -> str:
    attrs = dict(ATTR_RE.findall(tag))
    has_theme = any(k.endswith("Theme") or k == "cstheme" for k in attrs)
    if not has_theme and not force:
        return tag

    fallback = heading_font if is_heading_context else body_font
    if force:
        values = {attr: fallback for attr in FONT_ATTRS}
    else:
        explicit = {k: v for k, v in attrs.items() if k in FONT_ATTRS and v}
        # 已有显式字体就沿用，缺失的槽位用上下文默认值补齐，保证中英同源
        base = explicit.get("eastAsia") or explicit.get("ascii") or fallback
        values = {attr: explicit.get(attr, base) for attr in FONT_ATTRS}

    new_attrs = "".join(f' w:{k}="{values[k]}"' for k in FONT_ATTRS)
    return f"<w:rFonts{new_attrs}/>"


def _sanitize_styles_xml(
    xml: str, heading_font: str, body_font: str, force: bool = False
) -> tuple[str, int]:
    """styles.xml 按样式块处理：标题样式用标题字体，其余用正文字体。"""
    touched = 0

    def fix_block(block: str, is_heading: bool) -> str:
        nonlocal touched

        def repl(m):
            nonlocal touched
            fixed = _fix_rfonts_tag(
                m.group(0), heading_font, body_font, is_heading, force
            )
            if fixed != m.group(0):
                touched += 1
            return fixed

        return RFONTS_RE.sub(repl, block)

    # docDefaults 先单独处理（正文字体）
    m = re.search(r"<w:docDefaults>.*?</w:docDefaults>", xml, re.S)
    if m:
        fixed = fix_block(m.group(0), False)
        xml = xml[: m.start()] + fixed + xml[m.end():]

    def style_repl(m2):
        block = m2.group(0)
        sid = m2.group(2)
        is_heading = sid in HEADING_STYLE_IDS or sid.startswith(("Heading", "Title", "Subtitle"))
        return fix_block(block, is_heading)

    xml = re.sub(
        r'(<w:style\b[^>]*w:styleId="([^"]+)"[^>]*>.*?</w:style>)',
        style_repl,
        xml,
        flags=re.S,
    )
    return xml, touched


def sanitize_docx(
    path: str | Path,
    heading_font: str = "SimHei",
    body_font: str = "SimSun",
    force: bool = False,
    keep_backup: bool | None = None,
) -> int:
    """清理 docx 包内残留的主题字体属性，返回处理过的 rFonts 数量。"""
    path = Path(path)
    tmp_dir = Path(tempfile.mkdtemp(prefix="docx-sanitize-"))
    try:
        with zipfile.ZipFile(path) as zf:
            zf.extractall(tmp_dir)
            names = zf.namelist()

        touched = 0
        for rel in ("word/document.xml", "word/styles.xml"):
            p = tmp_dir / rel
            if not p.exists():
                continue
            xml = p.read_text(encoding="utf-8")
            if rel.endswith("styles.xml"):
                xml, n = _sanitize_styles_xml(xml, heading_font, body_font, force)
                touched += n
                p.write_text(xml, encoding="utf-8")
                continue

            def repl(m):
                nonlocal touched
                fixed = _fix_rfonts_tag(
                    m.group(0), heading_font, body_font, False, force
                )
                if fixed != m.group(0):
                    touched += 1
                return fixed

            p.write_text(RFONTS_RE.sub(repl, xml), encoding="utf-8")

        for rel in names:
            if re.match(r"word/(header|footer)\d*\.xml$", rel):
                p = tmp_dir / rel
                xml = p.read_text(encoding="utf-8")

                def repl2(m):
                    nonlocal touched
                    fixed = _fix_rfonts_tag(
                        m.group(0), heading_font, body_font, False, force
                    )
                    if fixed != m.group(0):
                        touched += 1
                    return fixed

                p.write_text(RFONTS_RE.sub(repl2, xml), encoding="utf-8")

        if keep_backup is None:
            keep_backup = force
        backup = path.with_suffix(path.suffix + ".bak")
        shutil.copy2(path, backup)
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            for rel in names:
                zf.write(tmp_dir / rel, rel)
        if keep_backup:
            print(f"备份：{backup}")
        else:
            backup.unlink()
        return touched
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


# --------------------------------------------------------------------------- #
# 校验
# --------------------------------------------------------------------------- #
def check_docx(path: str | Path) -> list[str]:
    """返回问题清单；空列表表示通过。"""
    problems: list[str] = []
    with zipfile.ZipFile(path) as zf:
        for rel in ("word/styles.xml", "word/document.xml"):
            try:
                xml = zf.read(rel).decode("utf-8")
            except KeyError:
                continue
            for tag in RFONTS_RE.findall(xml):
                attrs = dict(ATTR_RE.findall(tag))
                theme = [k for k in attrs if k.endswith("Theme") or k == "cstheme"]
                if theme:
                    problems.append(f"{rel}: 残留主题字体属性 {theme} → {tag}")
                ascii_f = attrs.get("ascii")
                ea_f = attrs.get("eastAsia")
                if ascii_f and ea_f and ascii_f != ea_f:
                    problems.append(
                        f"{rel}: 中英文字体不一致 ascii={ascii_f} eastAsia={ea_f} → {tag}"
                    )
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="清理/校验 docx 的中英文字体一致性")
    ap.add_argument("path", help="docx 路径")
    ap.add_argument("--fix", action="store_true", help="就地清理主题字体属性")
    ap.add_argument("--check", action="store_true", help="只校验（默认行为）")
    ap.add_argument("--backup", action="store_true", help="保留 .bak 备份（--force 时默认保留）")
    ap.add_argument("--force", action="store_true", help="连同显式字体一起改写为指定字体")
    ap.add_argument("--heading-font", default="SimHei")
    ap.add_argument("--body-font", default="SimSun")
    args = ap.parse_args()

    if args.fix:
        n = sanitize_docx(
            args.path,
            args.heading_font,
            args.body_font,
            force=args.force,
            keep_backup=args.backup or None,
        )
        print(f"已处理 {n} 处 rFonts")

    problems = check_docx(args.path)
    if problems:
        print(f"发现 {len(problems)} 处问题：")
        for item in problems[:40]:
            print("  -", item)
        return 1
    print("OK: 字体一致，无主题字体残留")
    return 0


if __name__ == "__main__":
    sys.exit(main())
