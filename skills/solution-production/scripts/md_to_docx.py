#!/usr/bin/env python3
"""通用 Markdown → 中文 docx 转换器（方案类公文排版）。

配套 `scripts/docx_style.py` 使用：字体统一为 SimHei（标题）/ SimSun（正文），
清除 python-docx 默认模板的主题字体属性，保存后自动做字体一致性校验。

支持的结构
----------
- `# 一级标题`：封面主标题（正文里再出现 `#` 会被当作章标题）
- 封面元信息：标题之后、首个 `##` 之前的 `**键**：值` 行
- `## 章` → Heading 1；`### 节` → Heading 2
- `| 表格 |`（首行为表头，自动深色表头、跨页重复表头、合计行自动合并）
- `- 列表`、`1. 有序列表`（每个列表独立编号）
- `> 提示块`（左侧竖线）
- 以「附录」开头的章自动另起一页

用法
----
    python3 scripts/md_to_docx.py 方案.md -o 方案.docx \
        --subtitle "Video Surveillance & Site Supervision" \
        --header "中维世纪（Jovision）｜XX 方案" \
        --page-break-prefix 附录

不加 `--subtitle` 时只在封面显示中文标题；封面元信息自动取自 Markdown。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION  # noqa: F401  (保留：分节扩展用)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docx_style import check_docx, normalize_document, sanitize_docx, set_font  # noqa: E402

ACCENT = RGBColor(0x1F, 0x4E, 0x5F)
GRAY = RGBColor(0x59, 0x59, 0x59)
HEAD_FONT = "SimHei"
BODY_FONT = "SimSun"

BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
META_RE = re.compile(r"^\*\*(.+?)\*\*[：:]\s*(.*)$")
NUM_RE = re.compile(r"^\d+\.\s")

COL_WIDTHS = {
    2: (28, 72),
    3: (20, 32, 48),
    4: (22, 26, 20, 32),
    5: (18, 14, 20, 16, 32),
    6: (16, 16, 20, 18, 15, 15),
    7: (11, 13, 18, 22, 8, 14, 14),
}


# --------------------------------------------------------------------------- #
# 低层排版工具
# --------------------------------------------------------------------------- #
def set_cell_shading(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def set_paragraph_border(paragraph, color: str = "1F4E5F", size: int = 12) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), str(size))
    left.set(qn("w:space"), "6")
    left.set(qn("w:color"), color)
    borders.append(left)
    p_pr.append(borders)


def add_field(paragraph, instr: str) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr_el, sep, end):
        run._r.append(el)


def add_runs(paragraph, text: str) -> None:
    pos = 0
    for m in BOLD_RE.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos:m.start()])
        run = paragraph.add_run(m.group(1))
        run.bold = True
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


# --------------------------------------------------------------------------- #
# 样式
# --------------------------------------------------------------------------- #
def style_document(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.size = Pt(10.5)
    set_font(normal.element, BODY_FONT)
    normal.paragraph_format.line_spacing = 1.45
    normal.paragraph_format.space_after = Pt(6)

    for name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
        st = doc.styles[name]
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = ACCENT
        set_font(st.element, HEAD_FONT)
        st.paragraph_format.space_before = Pt(16 if name == "Heading 1" else 10)
        st.paragraph_format.space_after = Pt(8)
        st.paragraph_format.keep_with_next = True

    for name in ("List Bullet", "List Number"):
        st = doc.styles[name]
        st.font.size = Pt(10.5)
        set_font(st.element, BODY_FONT)
        st.paragraph_format.line_spacing = 1.4
        st.paragraph_format.space_after = Pt(3)


def add_header_footer(doc: Document, header_text: str) -> None:
    section = doc.sections[0]
    # 封面不显示页眉页脚（正式文稿惯例），正文页从第 2 页开始编号
    section.different_first_page_header_footer = True
    p = section.header.paragraphs[0]
    p.text = header_text
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in p.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = GRAY
        set_font(run._element, HEAD_FONT)

    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("第 ")
    add_field(p, "PAGE")
    p.add_run(" 页 / 共 ")
    add_field(p, "NUMPAGES")
    p.add_run(" 页")
    for r in p.runs:
        r.font.size = Pt(8)
        r.font.color.rgb = GRAY
        set_font(r._element, HEAD_FONT)


# --------------------------------------------------------------------------- #
# 表格
# --------------------------------------------------------------------------- #
def repeat_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def no_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def add_table(doc: Document, rows: list[list[str]]) -> None:
    if not rows:
        return
    header, body = rows[0], rows[1:]
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    widths = COL_WIDTHS.get(len(header), tuple([100 // len(header)] * len(header)))
    col_widths = [Cm(16.4 * w / 100) for w in widths]

    hdr = table.rows[0]
    repeat_header(hdr)
    no_split(hdr)
    for i, text in enumerate(header):
        cell = hdr.cells[i]
        cell.width = col_widths[i]
        cell.text = ""
        cell.vertical_alignment = 1
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text.strip())
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_font(run._element, HEAD_FONT)
        set_cell_shading(cell, "1F4E5F")

    for row in body:
        tr = table.add_row()
        no_split(tr)
        cells = tr.cells
        if len(row) >= 3 and "合计" in row[0]:
            last_val = row[-1].strip()
            span = len(row) - 1 if last_val else len(row)
            target = cells[0]
            for j in range(1, span):
                target = target.merge(cells[j])
            target.text = ""
            p = target.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(p, row[0].strip())
            for run in p.runs:
                run.font.size = Pt(9)
                run.bold = True
                set_font(run._element, HEAD_FONT)
            if last_val:
                lc = table.rows[-1].cells[-1]
                lc.text = ""
                lp = lc.paragraphs[0]
                lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_runs(lp, last_val)
                for run in lp.runs:
                    run.font.size = Pt(9)
                    run.bold = True
                    set_font(run._element, HEAD_FONT)
            continue

        for i, text in enumerate(row):
            cell = cells[i]
            cell.width = col_widths[i]
            cell.text = ""
            cell.vertical_alignment = 1
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            add_runs(p, text.strip())
            for run in p.runs:
                run.font.size = Pt(9)

    for cell in table.rows[0].cells:
        for p in cell.paragraphs:
            p.paragraph_format.keep_with_next = True
    if len(rows) <= 8:
        for row in table.rows[:-1]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True

    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def parse_table_block(lines: list[str]) -> list[list[str]]:
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(set(c) <= {"-", ":", " "} for c in cells):
            continue
        rows.append(cells)
    return rows


# --------------------------------------------------------------------------- #
# 解析 Markdown
# --------------------------------------------------------------------------- #
def split_front(md: list[str]) -> tuple[str, list[tuple[str, str]], int]:
    """返回（主标题, 元信息, 正文起点行号）。"""
    title = ""
    meta: list[tuple[str, str]] = []
    i = 0
    while i < len(md) and not md[i].strip():
        i += 1
    if i < len(md) and md[i].startswith("# "):
        title = md[i][2:].strip()
        i += 1
    while i < len(md):
        line = md[i].strip()
        if line.startswith("## "):
            break
        m = META_RE.match(line)
        if m:
            meta.append((m.group(1).strip(), m.group(2).strip()))
        i += 1
    return title, meta, i


def number_list(md: list[str]) -> dict[int, int]:
    numbers: dict[int, int] = {}
    seq = 0
    for idx, raw in enumerate(md):
        if NUM_RE.match(raw):
            prev = md[idx - 1].strip() if idx > 0 else ""
            seq = seq + 1 if NUM_RE.match(prev) else 1
            numbers[idx] = seq
        else:
            seq = 0
    return numbers


def build_cover(doc: Document, title: str, subtitle: str, meta: list[tuple[str, str]]) -> None:
    for _ in range(4):
        doc.add_paragraph()

    for idx, chunk in enumerate(title.split("\n")):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(chunk.strip())
        run.font.size = Pt(30 if idx == 0 else 24)
        run.bold = True
        run.font.color.rgb = ACCENT
        set_font(run._element, HEAD_FONT)

    if subtitle:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(10)
        run = p.add_run(subtitle)
        run.font.size = Pt(11)
        run.font.color.rgb = GRAY
        set_font(run._element, HEAD_FONT)

    for _ in range(6):
        doc.add_paragraph()

    if meta:
        table = doc.add_table(rows=0, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for key, value in meta:
            cells = table.add_row().cells
            cells[0].text = ""
            cells[0].width = Cm(3.6)
            cells[1].width = Cm(8.4)
            r0 = cells[0].paragraphs[0].add_run(key)
            r0.bold = True
            r0.font.size = Pt(10)
            r0.font.color.rgb = GRAY
            set_font(r0._element, HEAD_FONT)
            r1 = cells[1].paragraphs[0].add_run(value)
            r1.font.size = Pt(10)
            set_font(r1._element, BODY_FONT)

    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #
def convert(md_path: Path, out_path: Path, subtitle: str, header: str, break_prefix: str) -> None:
    md = md_path.read_text(encoding="utf-8").splitlines()
    title, meta, start = split_front(md)
    if not title:
        raise SystemExit("未找到 `# 一级标题`，请检查 Markdown 或显式传入标题")

    doc = Document()
    normalize_document(doc, heading_font=HEAD_FONT, body_font=BODY_FONT)
    style_document(doc)
    add_header_footer(doc, header or title)

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.4)
    section.right_margin = Cm(2.2)

    build_cover(doc, title, subtitle, meta)

    numbers = number_list(md)
    i, n = start, len(md)
    while i < n:
        line = md[i].rstrip()

        if not line.strip() or line.strip() == "---":
            i += 1
            continue

        if line.startswith("### "):
            hp = doc.add_heading(line[4:].strip(), level=2)
            for hr in hp.runs:
                set_font(hr._element, HEAD_FONT)
            i += 1
            continue

        if line.startswith("## "):
            heading = line[3:].strip()
            if break_prefix and heading.startswith(break_prefix):
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            hp = doc.add_heading(heading, level=1)
            for hr in hp.runs:
                set_font(hr._element, HEAD_FONT)
            i += 1
            continue

        if line.startswith("# "):
            hp = doc.add_heading(line[2:].strip(), level=1)
            for hr in hp.runs:
                set_font(hr._element, HEAD_FONT)
            i += 1
            continue

        if line.lstrip().startswith("|"):
            block = []
            while i < n and md[i].lstrip().startswith("|"):
                block.append(md[i])
                i += 1
            add_table(doc, parse_table_block(block))
            continue

        if line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.4)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            add_runs(p, line[2:].strip())
            for run in p.runs:
                run.font.size = Pt(9.5)
                run.font.color.rgb = GRAY
            set_paragraph_border(p)
            i += 1
            continue

        if line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, line[2:].strip())
            i += 1
            continue

        if NUM_RE.match(line):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.first_line_indent = Cm(-0.8)
            p.paragraph_format.space_after = Pt(3)
            p.add_run(f"{numbers.get(i, 1)}. ")
            add_runs(p, NUM_RE.sub("", line))
            i += 1
            continue

        p = doc.add_paragraph()
        add_runs(p, line.strip())
        i += 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)

    touched = sanitize_docx(out_path, heading_font=HEAD_FONT, body_font=BODY_FONT)
    problems = check_docx(out_path)
    if problems:
        for item in problems[:20]:
            print("FONT-CHECK:", item)
        raise SystemExit(f"字体一致性校验未通过（{len(problems)} 处）")
    print(f"written {out_path}（清理主题字体 {touched} 处，字体校验通过）")


def main() -> None:
    ap = argparse.ArgumentParser(description="Markdown → 中文方案 docx")
    ap.add_argument("md", help="Markdown 文件")
    ap.add_argument("-o", "--out", required=True, help="输出 docx 路径")
    ap.add_argument("--subtitle", default="", help="封面英文副标题")
    ap.add_argument("--header", default="", help="页眉文字（默认用主标题）")
    ap.add_argument("--page-break-prefix", default="附录", help="以此开头的章另起一页；传空串关闭")
    args = ap.parse_args()

    convert(Path(args.md), Path(args.out), args.subtitle, args.header, args.page_break_prefix)


if __name__ == "__main__":
    main()
