r"""
OAIF Main Thesis v2.0 — Read-Only Reading Copy Exporter (ZH-TW)
===============================================================
嚴格唯讀讀取已封存之 `09_thesis_v2_draft\zhtw_md\00..15`，
僅於 `11_reading_exports\` 產出兩份人類閱讀與實驗查詢複本：
  1. Word 2016 相容閱讀版（.docx，含標準 Heading 1-3 導覽階層、表格與等寬程式碼區塊）
  2. 極簡純文字檢索版（.md，去除複雜排版、連結語法與圖表標籤，零記憶體負擔供 Ctrl+F 查詢）

全程絕不更動 `09_thesis_v2_draft\` 或任何凍結基線。
"""

from __future__ import annotations

import datetime as dt
import hashlib
import re
from pathlib import Path
from typing import List, Tuple

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(r"C:\OAIF_Project")
SRC_DIR = ROOT / "09_thesis_v2_draft" / "zhtw_md"
OUT_DIR = ROOT / "11_reading_exports"

DOCX_OUT = OUT_DIR / "OAIF_Thesis_v2_0_ZHTW_Reading_Copy_20261214.docx"
PLAIN_MD_OUT = OUT_DIR / "OAIF_Thesis_v2_0_ZHTW_PlainSearch_20261214.md"

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
URL_RE = re.compile(r"https?://\S+|file:///\S+")
INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\n]+\*)")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def strip_yaml_frontmatter(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                return "\n".join(lines[idx + 1 :]).lstrip("\n")
    return text


def strip_links_and_images_plain(line: str) -> str:
    line = IMG_RE.sub(lambda m: f"（圖表略：{m.group(1) or '邏輯圖'}）", line)
    line = LINK_RE.sub(lambda m: m.group(1), line)
    line = URL_RE.sub("", line)
    return line.rstrip()


def strip_inline_md_for_plain(text: str) -> str:
    text = strip_links_and_images_plain(text)
    text = text.replace("**", "")
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", text)
    text = text.replace("`", "")
    # 清理多餘連續空白但保留縮排
    return re.sub(r"[ \t]{2,}", " ", text).rstrip()


def parse_md_table_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def is_table_separator(line: str) -> bool:
    s = line.strip()
    if "|" not in s:
        return False
    cells = parse_md_table_row(s)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in cells if c.strip() != "")


def collect_sources() -> List[Tuple[Path, str, str]]:
    files = sorted(SRC_DIR.glob("*.md"))
    if len(files) != 16:
        raise RuntimeError(f"Expected 16 source markdown files in {SRC_DIR}, found {len(files)}")
    result: List[Tuple[Path, str, str]] = []
    for p in files:
        raw = p.read_text(encoding="utf-8")
        body = strip_yaml_frontmatter(raw)
        result.append((p, sha256_file(p), body))
    return result


# =============================================================================
# 1. 極簡純文字 Markdown 檢索版（零圖表、零超連結、無複雜排版）
# =============================================================================
def build_plain_markdown(sources: List[Tuple[Path, str, str]]) -> str:
    # 先蒐集 H1 / H2 目錄供快速 Ctrl+F 跳轉
    toc_lines: List[str] = []
    body_blocks: List[str] = []

    for path, fsha, body in sources:
        lines = body.splitlines()
        out_lines: List[str] = []
        in_code = False
        i = 0
        while i < len(lines):
            raw_line = lines[i]
            stripped = raw_line.strip()

            # 程式碼區塊：保留純文字內容，去除圍欄語法標籤
            if stripped.startswith("```"):
                in_code = not in_code
                out_lines.append("[規格程式碼開始]" if in_code else "[規格程式碼結束]")
                i += 1
                continue
            if in_code:
                out_lines.append("  " + raw_line.rstrip())
                i += 1
                continue

            # 跳過純分隔線
            if stripped in ("---", "***", "___"):
                i += 1
                continue

            # Markdown 表格轉為極簡易讀純文字列表（零排版線條，方便 Ctrl+F）
            if stripped.startswith("|") and i + 1 < len(lines) and is_table_separator(lines[i + 1]):
                headers = [strip_inline_md_for_plain(c) for c in parse_md_table_row(raw_line)]
                i += 2
                row_idx = 0
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [strip_inline_md_for_plain(c) for c in parse_md_table_row(lines[i])]
                    row_idx += 1
                    pairs = []
                    for col_i, val in enumerate(cells):
                        if not val:
                            continue
                        h = headers[col_i] if col_i < len(headers) else f"欄{col_i+1}"
                        pairs.append(f"{h}：{val}")
                    if pairs:
                        out_lines.append(f"- [表項 {row_idx}] " + " ｜ ".join(pairs))
                    i += 1
                out_lines.append("")
                continue

            # 標題：保留 # / ## / ### 以利快速檢索，但去粗體/反引號/連結
            m_head = re.match(r"^(#{1,3})\s+(.*)$", stripped)
            if m_head:
                hashes, title_raw = m_head.group(1), m_head.group(2)
                clean_title = strip_inline_md_for_plain(title_raw)
                # 去除行尾純交叉參照標籤 [xref: ...] 仍保留於正文，目錄僅列標題
                if len(hashes) <= 2:
                    indent = "" if len(hashes) == 1 else "  "
                    toc_lines.append(f"{indent}- {clean_title}")
                out_lines.append(f"{hashes} {clean_title}")
                i += 1
                continue

            # 引言塊 >
            if stripped.startswith(">"):
                q_text = strip_inline_md_for_plain(stripped.lstrip(">").strip())
                if q_text:
                    out_lines.append(f"  [重點] {q_text}")
                i += 1
                continue

            # 一般段落與清單
            clean_line = strip_inline_md_for_plain(raw_line)
            out_lines.append(clean_line)
            i += 1

        # 合併過多連續空行
        compact = re.sub(r"\n{3,}", "\n\n", "\n".join(out_lines).strip())
        body_blocks.append(f"=== 來源分冊：{path.name} (SHA12: {fsha[:12].upper()}) ===\n\n{compact}")

    header = [
        "# OAIF 主論文 v2.0 繁體中文純文字檢索版（供實驗對照用）",
        "",
        "說明：本檔係自已封存之 09_thesis_v2_draft/zhtw_md（Git 里程碑 1bd2303，封包根雜湊 29EAB7C31489）唯讀合併產出之極簡純文字複本。",
        "本檔刻意移除複雜表格排版、圖表、超連結與修飾符號，方便於低記憶體佔用下以任何文字編輯器進行 Ctrl+F 檢索。",
        f"匯出時間（UTC）：{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
        "",
        "## 快速章節目錄（可直接複製關鍵字 Ctrl+F 跳轉）",
        "",
        *toc_lines,
        "",
        "======================================================================",
        "",
    ]
    return "\n".join(header) + "\n\n======================================================================\n\n".join(body_blocks) + "\n"


# =============================================================================
# 2. Word 2016 相容閱讀版（.docx）
# =============================================================================
def set_run_fonts(run, east_asia: str = "Microsoft JhengHei", latin: str = "Calibri", size_pt: float | None = None, color_rgb: Tuple[int, int, int] | None = None):
    run.font.name = latin
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:eastAsia"), east_asia)
    rFonts.set(qn("w:ascii"), latin)
    rFonts.set(qn("w:hAnsi"), latin)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if color_rgb is not None:
        run.font.color.rgb = RGBColor(*color_rgb)


def add_formatted_runs(paragraph, text: str, base_size: float = 10.5, base_color: Tuple[int, int, int] | None = None):
    cleaned = strip_links_and_images_plain(text)
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(cleaned):
        if m.start() > pos:
            r = paragraph.add_run(cleaned[pos : m.start()])
            set_run_fonts(r, size_pt=base_size, color_rgb=base_color)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            r = paragraph.add_run(tok[2:-2])
            r.bold = True
            set_run_fonts(r, size_pt=base_size, color_rgb=base_color)
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            set_run_fonts(r, east_asia="Microsoft JhengHei", latin="Consolas", size_pt=max(base_size - 0.5, 9.0), color_rgb=(20, 60, 110))
        elif tok.startswith("*") and tok.endswith("*"):
            r = paragraph.add_run(tok[1:-1])
            r.italic = True
            set_run_fonts(r, size_pt=base_size, color_rgb=base_color)
        pos = m.end()
    if pos < len(cleaned):
        r = paragraph.add_run(cleaned[pos:])
        set_run_fonts(r, size_pt=base_size, color_rgb=base_color)


def enable_update_fields_on_open(document: docx.Document):
    settings = document.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)


def add_word_toc_field(document: docx.Document):
    p = document.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "（於 Word 2016 開啟時按右鍵「更新功能變數」或點選「是」，即可自動填入頁碼目錄；亦可直接開啟「檢視 → 瀏覽窗格」快速跳轉所有章節。）"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(placeholder)
    run._r.append(fld_end)
    set_run_fonts(run, size_pt=9.5, color_rgb=(90, 90, 90))


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    trPr.append(tblHeader)


def configure_styles(document: docx.Document):
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(5)
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:eastAsia"), "Microsoft JhengHei")
    rFonts.set(qn("w:ascii"), "Calibri")
    rFonts.set(qn("w:hAnsi"), "Calibri")

    heading_specs = [
        ("Heading 1", 16, (18, 52, 96), 14, 6),
        ("Heading 2", 13, (28, 72, 120), 11, 4),
        ("Heading 3", 11.5, (40, 90, 130), 8, 3),
    ]
    for style_name, sz, rgb, before_pt, after_pt in heading_specs:
        st = document.styles[style_name]
        st.font.name = "Calibri"
        st.font.size = Pt(sz)
        st.font.bold = True
        st.font.color.rgb = RGBColor(*rgb)
        st.paragraph_format.space_before = Pt(before_pt)
        st.paragraph_format.space_after = Pt(after_pt)
        st.paragraph_format.keep_with_next = True
        hrPr = st.element.get_or_add_rPr()
        hrFonts = hrPr.find(qn("w:rFonts"))
        if hrFonts is None:
            hrFonts = OxmlElement("w:rFonts")
            hrPr.insert(0, hrFonts)
        hrFonts.set(qn("w:eastAsia"), "Microsoft JhengHei")
        hrFonts.set(qn("w:ascii"), "Calibri")
        hrFonts.set(qn("w:hAnsi"), "Calibri")


def build_docx(sources: List[Tuple[Path, str, str]], out_path: Path):
    doc = docx.Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.85)
        sec.right_margin = Inches(0.85)

    configure_styles(doc)
    enable_update_fields_on_open(doc)

    # 封面／唯讀來源宣告區塊
    p_title = doc.add_paragraph()
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(6)
    rt = p_title.add_run("開放公理整合框架（OAIF）主論文 v2.0 — 繁體中文人類閱讀版")
    rt.bold = True
    set_run_fonts(rt, size_pt=18, color_rgb=(15, 45, 85))

    meta_lines = [
        "作者（人類意識架構校準者 / AST）：Yi-Wei \"Charlotte\" Lee（李翊維）",
        "文件性質：實驗前唯讀整合閱讀複本（非正典修改版；正典封存於 09_thesis_v2_draft/zhtw_md/）",
        "正典基線：Git 里程碑 commit 1bd2303｜封包根雜湊 29EAB7C31489｜Inventory v1.1（E83D2A7CE112）",
        "審計狀態：雙節點 0 缺口閉環（Astra 終審 2026-12-14 02:02:24 GMT，Remaining Defects: NONE）；實驗數據待 Suite B 實測完成後再併入",
        f"匯出時間（UTC）：{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
    ]
    for ml in meta_lines:
        pm = doc.add_paragraph()
        pm.paragraph_format.space_after = Pt(2)
        rm = pm.add_run(ml)
        set_run_fonts(rm, size_pt=9.5, color_rgb=(75, 75, 75))

    p_toc_h = doc.add_paragraph()
    p_toc_h.paragraph_format.space_before = Pt(10)
    rth = p_toc_h.add_run("目錄（Word 2016 自動目錄與左側瀏覽窗格皆已啟用）")
    rth.bold = True
    set_run_fonts(rth, size_pt=11.5, color_rgb=(20, 60, 105))
    add_word_toc_field(doc)
    doc.add_page_break()

    for idx_file, (path, fsha, body) in enumerate(sources):
        if idx_file > 0:
            doc.add_page_break()

        lines = body.splitlines()
        in_code = False
        code_buf: List[str] = []
        i = 0
        while i < len(lines):
            raw_line = lines[i]
            stripped = raw_line.strip()

            if stripped.startswith("```"):
                if not in_code:
                    in_code = True
                    code_buf = []
                else:
                    in_code = False
                    if code_buf:
                        p_code = doc.add_paragraph()
                        p_code.paragraph_format.left_indent = Inches(0.2)
                        p_code.paragraph_format.space_before = Pt(3)
                        p_code.paragraph_format.space_after = Pt(5)
                        p_code.paragraph_format.line_spacing = 1.08
                        rc = p_code.add_run("\n".join(code_buf))
                        set_run_fonts(rc, east_asia="Microsoft JhengHei", latin="Consolas", size_pt=8.5, color_rgb=(30, 30, 30))
                    code_buf = []
                i += 1
                continue

            if in_code:
                code_buf.append(raw_line.rstrip())
                i += 1
                continue

            if not stripped or stripped in ("---", "***", "___"):
                i += 1
                continue

            # 表格
            if stripped.startswith("|") and i + 1 < len(lines) and is_table_separator(lines[i + 1]):
                headers = parse_md_table_row(raw_line)
                i += 2
                data_rows: List[List[str]] = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    data_rows.append(parse_md_table_row(lines[i]))
                    i += 1
                ncols = max(len(headers), max((len(r) for r in data_rows), default=0))
                if ncols > 0:
                    tbl = doc.add_table(rows=1 + len(data_rows), cols=ncols)
                    tbl.style = "Table Grid"
                    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                    set_repeat_table_header(tbl.rows[0])
                    for c_idx in range(ncols):
                        cell = tbl.rows[0].cells[c_idx]
                        set_cell_shading(cell, "E8EEF5")
                        cp = cell.paragraphs[0]
                        cp.paragraph_format.space_after = Pt(2)
                        txt = headers[c_idx] if c_idx < len(headers) else ""
                        add_formatted_runs(cp, f"**{txt}**" if txt and not txt.startswith("**") else txt, base_size=9.0, base_color=(15, 45, 85))
                    for r_idx, r_vals in enumerate(data_rows):
                        for c_idx in range(ncols):
                            cell = tbl.rows[r_idx + 1].cells[c_idx]
                            cp = cell.paragraphs[0]
                            cp.paragraph_format.space_after = Pt(2)
                            txt = r_vals[c_idx] if c_idx < len(r_vals) else ""
                            add_formatted_runs(cp, txt, base_size=9.0)
                    p_sp = doc.add_paragraph()
                    p_sp.paragraph_format.space_after = Pt(3)
                continue

            # 標題 H1-H3
            m_head = re.match(r"^(#{1,3})\s+(.*)$", stripped)
            if m_head:
                level = len(m_head.group(1))
                title_clean = strip_links_and_images_plain(m_head.group(2))
                title_clean = title_clean.replace("**", "").replace("`", "")
                p_h = doc.add_heading(level=level)
                rh = p_h.add_run(title_clean)
                set_run_fonts(rh, size_pt={1: 16, 2: 13, 3: 11.5}[level], color_rgb={1: (18, 52, 96), 2: (28, 72, 120), 3: (40, 90, 130)}[level])
                rh.bold = True
                i += 1
                continue

            # 引言塊 >
            if stripped.startswith(">"):
                q_lines = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    q_lines.append(lines[i].strip().lstrip(">").strip())
                    i += 1
                pq = doc.add_paragraph()
                pq.paragraph_format.left_indent = Inches(0.3)
                pq.paragraph_format.space_before = Pt(3)
                pq.paragraph_format.space_after = Pt(5)
                add_formatted_runs(pq, " ".join(q_lines), base_size=10.0, base_color=(55, 70, 90))
                continue

            # 項目符號清單
            m_bul = re.match(r"^(\s*)[-*]\s+(.*)$", raw_line)
            if m_bul:
                indent_spaces = len(m_bul.group(1))
                pb = doc.add_paragraph(style="List Bullet")
                if indent_spaces >= 2:
                    pb.paragraph_format.left_indent = Inches(0.55)
                pb.paragraph_format.space_after = Pt(2)
                add_formatted_runs(pb, m_bul.group(2), base_size=10.5)
                i += 1
                continue

            # 編號清單
            m_num = re.match(r"^(\s*)(\d+)\.\s+(.*)$", raw_line)
            if m_num:
                indent_spaces = len(m_num.group(1))
                pn = doc.add_paragraph()
                pn.paragraph_format.left_indent = Inches(0.35 if indent_spaces < 2 else 0.6)
                pn.paragraph_format.first_line_indent = Inches(-0.2)
                pn.paragraph_format.space_after = Pt(2)
                add_formatted_runs(pn, f"{m_num.group(2)}. {m_num.group(3)}", base_size=10.5)
                i += 1
                continue

            # 獨立數學區塊 $$...$$
            if stripped.startswith("$$"):
                math_lines = [stripped]
                if not (len(stripped) > 2 and stripped.endswith("$$")):
                    i += 1
                    while i < len(lines):
                        math_lines.append(lines[i].strip())
                        if lines[i].strip().endswith("$$"):
                            break
                        i += 1
                pm = doc.add_paragraph()
                pm.paragraph_format.left_indent = Inches(0.35)
                pm.paragraph_format.space_before = Pt(3)
                pm.paragraph_format.space_after = Pt(5)
                rm = pm.add_run(" ".join(math_lines))
                set_run_fonts(rm, east_asia="Microsoft JhengHei", latin="Consolas", size_pt=9.5, color_rgb=(25, 50, 80))
                i += 1
                continue

            # 一般段落
            pp = doc.add_paragraph()
            add_formatted_runs(pp, stripped, base_size=10.5)
            i += 1

    doc.save(str(out_path))


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sources = collect_sources()

    plain_text = build_plain_markdown(sources)
    PLAIN_MD_OUT.write_text(plain_text, encoding="utf-8")

    build_docx(sources, DOCX_OUT)

    print(f"SOURCES_READ | count={len(sources)} | dir={SRC_DIR}")
    print(f"PLAIN_MD_OUT | path={PLAIN_MD_OUT} | bytes={PLAIN_MD_OUT.stat().st_size} | sha12={sha256_file(PLAIN_MD_OUT)[:12].upper()}")
    print(f"DOCX_OUT     | path={DOCX_OUT} | bytes={DOCX_OUT.stat().st_size} | sha12={sha256_file(DOCX_OUT)[:12].upper()}")


if __name__ == "__main__":
    main()
