# -*- coding: utf-8 -*-
r"""
OAIF IIE Fragmented Logic Diagram Generator (Visio 2016-Strict SVG 1.1 + Mermaid)
=================================================================================
Modeled directly on Human AST Yi-Wei Charlotte Lee's fragmented teaching flowchart style:
  - A4 Landscape proportions (1122 x 794), high-contrast B&W academic print layout
  - Atomic single-line rectangular boxes holding locked Terminology Lock strings only
  - Bold orthogonal right-angle buses (primary hierarchy / flow) + dotted rails (reject / feedback)
  - STRICT Visio 2016 Professional SVG 1.1 compatibility (verified empirically by Human AST):
      * version="1.1", xmlns="http://www.w3.org/2000/svg"
      * ZERO <defs>, ZERO <marker>, ZERO url(#...), ZERO SVG 2.0 orient="auto-start-reverse"
      * Explicit geometric <polygon> arrowheads + single font family ("Microsoft JhengHei")
Outputs strictly into C:\OAIF_Project\09_thesis_v2_draft\diagrams\.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

OUT_DIR = Path(r"C:\OAIF_Project\09_thesis_v2_draft\diagrams")
FONT = "Microsoft JhengHei"


class VisioSvgCanvas:
    def __init__(self, width: int = 1122, height: int = 794) -> None:
        self.w = width
        self.h = height
        self.elems: list[str] = [
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="#FFFFFF" stroke="none"/>'
        ]

    def title_box(self, x: int, y: int, w: int, h: int, text: str, font_size: int = 16) -> None:
        self.elems.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFFFFF" stroke="#000000" stroke-width="1.8"/>'
        )
        cy = y + h // 2 + int(font_size * 0.35)
        self.elems.append(
            f'<text x="{x + 12}" y="{cy}" font-family="{FONT}" font-size="{font_size}" font-weight="bold" fill="#000000">{escape(text)}</text>'
        )

    def box(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        text: str,
        bold: bool = False,
        stroke_w: float = 1.0,
        font_size: int = 11.5,
        align: str = "middle",
        dashed: bool = False,
    ) -> tuple[int, int, int, int]:
        dash = ' stroke-dasharray="5,3"' if dashed else ""
        self.elems.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFFFFF" stroke="#000000" stroke-width="{stroke_w}"{dash}/>'
        )
        weight = ' font-weight="bold"' if bold else ""
        lines = text.split("\n")
        if len(lines) == 1:
            tx = x + w // 2 if align == "middle" else x + 8
            anchor = ' text-anchor="middle"' if align == "middle" else ""
            ty = y + h // 2 + int(font_size * 0.35)
            self.elems.append(
                f'<text x="{tx}" y="{ty}"{anchor} font-family="{FONT}" font-size="{font_size}"{weight} fill="#000000">{escape(lines[0])}</text>'
            )
        else:
            line_h = int(font_size * 1.35)
            start_y = y + (h - line_h * (len(lines) - 1)) // 2 + int(font_size * 0.35)
            for idx, ln in enumerate(lines):
                tx = x + w // 2 if align == "middle" else x + 8
                anchor = ' text-anchor="middle"' if align == "middle" else ""
                self.elems.append(
                    f'<text x="{tx}" y="{start_y + idx * line_h}"{anchor} font-family="{FONT}" font-size="{font_size}"{weight} fill="#000000">{escape(ln)}</text>'
                )
        return (x, y, w, h)

    def label(self, x: int, y: int, text: str, font_size: int = 11, bold: bool = False, align: str = "middle") -> None:
        weight = ' font-weight="bold"' if bold else ""
        anchor = f' text-anchor="{align}"'
        self.elems.append(
            f'<text x="{x}" y="{y}"{anchor} font-family="{FONT}" font-size="{font_size}"{weight} fill="#000000">{escape(text)}</text>'
        )

    def _arrowhead(self, x: int, y: int, direction: str, size: int = 7) -> None:
        if direction == "right":
            pts = f"{x},{y} {x - size},{y - size // 2 - 1} {x - size},{y + size // 2 + 1}"
        elif direction == "left":
            pts = f"{x},{y} {x + size},{y - size // 2 - 1} {x + size},{y + size // 2 + 1}"
        elif direction == "down":
            pts = f"{x},{y} {x - size // 2 - 1},{y - size} {x + size // 2 + 1},{y - size}"
        elif direction == "up":
            pts = f"{x},{y} {x - size // 2 - 1},{y + size} {x + size // 2 + 1},{y + size}"
        else:
            raise ValueError(direction)
        self.elems.append(f'<polygon points="{pts}" fill="#000000" stroke="none"/>')

    def ortho_arrow(
        self,
        points: list[tuple[int, int]],
        stroke_w: float = 2.2,
        dotted: bool = False,
        arrow: bool = True,
    ) -> None:
        dash = ' stroke-dasharray="3,4"' if dotted else ""
        pts_str = " ".join(f"{px},{py}" for px, py in points)
        self.elems.append(
            f'<polyline points="{pts_str}" fill="none" stroke="#000000" stroke-width="{stroke_w}"{dash}/>'
        )
        if arrow and len(points) >= 2:
            x1, y1 = points[-2]
            x2, y2 = points[-1]
            if x2 > x1:
                direction = "right"
            elif x2 < x1:
                direction = "left"
            elif y2 > y1:
                direction = "down"
            else:
                direction = "up"
            self._arrowhead(x2, y2, direction)

    def divider(self, x1: int, y1: int, x2: int, y2: int, text: str, box_w: int = 660) -> None:
        self.elems.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000000" stroke-width="2.0" stroke-dasharray="8,4"/>'
        )
        mid_x = (x1 + x2) // 2
        self.elems.append(
            f'<rect x="{mid_x - box_w // 2}" y="{y1 - 13}" width="{box_w}" height="26" fill="#FFFFFF" stroke="#000000" stroke-width="1.4" stroke-dasharray="6,3"/>'
        )
        self.label(mid_x, y1 + 4, text, font_size=11, bold=True)

    def render(self) -> str:
        body = "\n  ".join(self.elems)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n'
            f"  {body}\n"
            "</svg>\n"
        )


def build_fig_01() -> tuple[str, str]:
    c = VisioSvgCanvas(1122, 794)
    c.title_box(24, 16, 620, 34, "[FIG_01] OAIF 雙支柱與雙流硬隔離拓樸 (Dual-Pillar & Dual-Pipeline)")
    c.label(1098, 30, "人類側流道 A 邏輯圖（描繪雙支柱架構；圖件禁止進入流道 B）", font_size=10.5, bold=True, align="end")
    c.label(1098, 46, "Ch. 2 (§2.8) / Ch. 3 (§3.1.2) | IIE Tier-1", font_size=10.5, align="end")

    # Section (一) Pipeline B: Integration Pillar
    c.box(24, 68, 212, 34, "(一) 流道 B：Integration 支柱", bold=True, stroke_w=1.6, font_size=12.5)
    c.box(258, 68, 238, 34, "(A) 「OAIF v2.1」工具類輪廓型態", bold=True, font_size=11.5)
    c.box(520, 68, 224, 34, "(B) 「S-Layer」語義邊界層", bold=True, font_size=11.5)
    c.box(770, 68, 328, 34, "(C) 「OAIF v3.0」智慧類輪廓型態", bold=True, font_size=11.5)

    c.ortho_arrow([(236, 85), (258, 85)])
    c.ortho_arrow([(496, 85), (520, 85)])
    c.ortho_arrow([(744, 85), (770, 85)])

    # Column A: v2.1 atomic nodes
    c.box(258, 120, 238, 28, "(1) 「非語義資訊蒐集」Axiom-1 (v2.1)", font_size=10.5)
    c.box(258, 156, 238, 28, "(2) 「觀測連續性」II-03-012 (B-INV-4)", font_size=10.5)
    c.box(258, 192, 238, 28, "(3) 排除：內生語義／倫理／Axiom-0", font_size=10.5)
    c.box(258, 228, 238, 28, "(4) 產出：未驗非語義軌跡候選工件", font_size=10.5)
    c.ortho_arrow([(248, 85), (248, 242), (258, 242)])
    c.ortho_arrow([(248, 134), (258, 134)])
    c.ortho_arrow([(248, 170), (258, 170)])
    c.ortho_arrow([(248, 206), (258, 206)])

    # Column B: S-Layer atomic nodes (T2-01 FIX: DENY exits strictly from Decision Gate; ALLOW exits to dedicated v3.0 input port!)
    c.box(520, 120, 224, 28, "(1) 檢查點：CP-0..CP-7, CP-Y1..Y3", font_size=10.5)
    c.box(520, 156, 224, 28, "(2) 強制：「非語義不變項」B-INV-1..6", font_size=10.5)
    c.box(520, 194, 224, 48, "(3) 決策閘門：SL_DECISION\n僅輸出 ALLOW / DENY\n（放行限 V.A 五工件＋枚舉／槽位）", bold=True, stroke_w=1.5, font_size=10.5)
    c.ortho_arrow([(510, 85), (510, 218), (520, 218)])
    c.ortho_arrow([(510, 134), (520, 134)])
    c.ortho_arrow([(510, 170), (520, 170)])

    # T2-01 FIX: DENY dotted loop exits strictly from (3) Decision Gate bottom (632, 242) -> external rebuild on v2.1
    c.ortho_arrow([(632, 242), (632, 316), (377, 316), (377, 256)], dotted=True)
    c.label(505, 308, "DENY（自決策閘門）→ 退回外部重建（禁止靜默內部清洗）", font_size=10.5, bold=True)

    # Column C: v3.0 dedicated input port + strictly internal constitutive axioms & ZPEA/ZPES (T2-01 FIX)
    c.box(770, 120, 328, 30, "(0) 單向輸入端：已驗非語義軌跡與保留槽位", bold=True, stroke_w=1.4, font_size=10.5)
    # ALLOW solid arrow from S-Layer Decision Gate (744, 218) cleanly UP into v3.0 dedicated input port (770, 135) — NEVER touching ZPEA/ZPES!
    c.ortho_arrow([(744, 218), (757, 218), (757, 135), (770, 135)])
    c.label(757, 232, "ALLOW", font_size=9.5, bold=True)

    # v3.0 strictly internal constitutive architecture (isolated inside its own dashed internal frame)
    c.elems.append('<rect x="770" y="160" width="328" height="176" fill="none" stroke="#000000" stroke-width="1.1" stroke-dasharray="4,3"/>')
    c.label(934, 174, "v3.0 內部構成架構（由 v3.0 自身獨立生成，不自 v2.1 繼承）", font_size=10, bold=True)
    c.box(782, 182, 304, 26, "(1) 「理解連續性」Axiom-0 (自身歷史滿足)", font_size=10.5)
    c.box(782, 214, 304, 26, "(2) 「內生語義」與「內生倫理」Axiom-1 (v3.0)", font_size=10.5)
    c.box(782, 246, 304, 26, "(3) 「長期語義穩定性」Semantic Axiom-2 (v3.0)", font_size=10.5)
    c.box(782, 278, 304, 26, "(4) 「ZPEA / ZPES」四項前置條件 (A–D)", font_size=10.5)
    c.label(934, 326, "單向依賴：v2.x → v3.0（嚴禁語義反向流動回寫 v2.1）", font_size=10.5, bold=True)

    # HARD FIREWALL DIVIDER
    c.divider(24, 368, 1098, 368, "硬流道防火牆：流道 A 人類側語義邏輯圖與範例「永久禁止」進入流道 B 移交封包")

    # Section (二) Pipeline A: Open Exploration Pillar (Revisable Hypotheses)
    c.box(24, 412, 235, 36, "(二) 流道 A：Open 探索支柱", bold=True, stroke_w=1.6, font_size=12.5)
    c.box(24, 458, 235, 28, "位階：可修訂、可否證之結構假說", font_size=10.5, dashed=True)

    c.box(290, 412, 240, 36, "(A) 「Tier 0」正典形式核心", bold=True, font_size=11.5)
    c.box(560, 412, 255, 36, "(B) 「TIDB」過渡期解壓橋接 (DP-7)", bold=True, font_size=11.5)
    c.box(845, 412, 251, 36, "(C) 人類「AST」意識架構校準者", bold=True, font_size=11.5)

    c.ortho_arrow([(259, 430), (290, 430)])
    c.ortho_arrow([(530, 430), (560, 430)])
    c.ortho_arrow([(815, 430), (845, 430)])

    # Pipeline A Column A
    c.box(290, 468, 240, 30, "(1) Inventory v1.1 (4,585 鎖)", font_size=11)
    c.box(290, 508, 240, 30, "(2) 「術語鎖」壓縮可逆性錨點", font_size=11)
    c.box(290, 548, 240, 30, "(3) 形式規格與 SHA-256 錨點", font_size=11)
    c.ortho_arrow([(278, 430), (278, 563), (290, 563)])
    c.ortho_arrow([(278, 483), (290, 483)])
    c.ortho_arrow([(278, 523), (290, 523)])

    # Pipeline A Column B
    c.box(560, 468, 255, 30, "(1) Tier 1：「去文法最小語義邏輯圖」", font_size=11)
    c.box(560, 508, 255, 30, "(2) Tier 2：省略項清單＋邊界反例", font_size=11)
    c.box(560, 548, 255, 30, "(3) 強制附帶：Tier 0 回查錨點", font_size=11)
    c.box(560, 588, 255, 30, "(4) 零語義主體／零倫理問責地位", bold=True, font_size=11)
    c.ortho_arrow([(548, 430), (548, 603), (560, 603)])
    c.ortho_arrow([(548, 483), (560, 483)])
    c.ortho_arrow([(548, 523), (560, 523)])
    c.ortho_arrow([(548, 563), (560, 563)])

    # Pipeline A Column C
    c.box(845, 468, 251, 30, "(1) 唯一倫理問責與實質否決主體", font_size=11)
    c.box(845, 508, 251, 30, "(2) 紀錄：ACCEPT / REJECT / DEFER", font_size=11)
    c.box(845, 548, 251, 30, "(3) 無法回查／看不懂 → 停駐待決", font_size=11)
    c.box(845, 588, 251, 30, "(4) 「HGPI」治理程序 (Appendix H)", font_size=11)
    c.ortho_arrow([(833, 430), (833, 603), (845, 603)])
    c.ortho_arrow([(833, 483), (845, 483)])
    c.ortho_arrow([(833, 523), (845, 523)])
    c.ortho_arrow([(833, 563), (845, 563)])

    # Dotted AST -> Tier 0 Direct Back-check loop
    c.ortho_arrow([(970, 618), (970, 668), (410, 668), (410, 578)], dotted=True)
    c.label(690, 660, "AST 直接回查 Tier 0 原始根據（防橡皮圖章；開放探索成效待 Appendix K 檢驗）", font_size=11, bold=True)

    # Bottom Structural Hypothesis Registry Strip
    c.box(24, 706, 235, 34, "(三) 平行多元假說 (待 App. K 驗證)", bold=True, font_size=11.5)
    c.box(290, 706, 250, 34, "「IIE」譯理資訊熵 (Ch. 10)", font_size=11)
    c.box(565, 706, 250, 34, "「DP-8 / DP-9」來源與證據多元性", font_size=11)
    c.box(840, 706, 256, 34, "「DP-10」獨立平行觀測節點", font_size=11)
    c.ortho_arrow([(259, 723), (290, 723)])
    c.ortho_arrow([(540, 723), (565, 723)])
    c.ortho_arrow([(815, 723), (840, 723)])

    c.label(1098, 774, "FIG_01 | Strict SVG 1.1 (Visio 2016 Verified) | Pipeline A Human-Side Diagram | OAIF v2.0 Draft", font_size=10, align="end")

    mmd = """%% FIG_01: OAIF Dual-Pillar & Dual-Pipeline Hard-Isolated Topology (Pipeline A Human-Side Diagram)
flowchart LR
    subgraph PB["(一) 流道 B：Integration 支柱 (正典公理邊界)"]
        V21["(A) OAIF v2.1 工具類輪廓型態<br/>Axiom-1(v2.1) | 觀測連續性 II-03-012"]
        SL["(B) S-Layer 語義邊界層<br/>CP-0..CP-7, CP-Y1..Y3 | SL_DECISION"]
        V30_IN["(C0) v3.0 單向輸入端<br/>已驗 V.A 五工件＋枚舉／保留槽位"]
        V30_CORE["(C1-C4) v3.0 內部構成架構<br/>Axiom-0 | Axiom-1 | Sem. Axiom-2 | ZPEA/ZPES"]
        V21 --> SL
        SL -->|"ALLOW"| V30_IN
        V30_IN -.->|"僅供單向非語義讀取"| V30_CORE
        SL -.->|"DENY → 退回外部重建"| V21
    end
    subgraph PA["(二) 流道 A：Open 探索支柱 (可修訂、可否證結構假說)"]
        T0["(A) Tier 0 正典形式核心<br/>Inventory v1.1 | 術語鎖 | SHA-256"]
        TIDB["(B) TIDB (DP-7)<br/>Tier 1 邏輯圖 + Tier 2 反例 + 省略項"]
        AST["(C) 人類 AST 意識架構校準者<br/>ACCEPT / REJECT / DEFER + 實質否決權"]
        T0 --> TIDB --> AST
        AST -.->|"直接回查 Tier 0"| T0
    end
    PA x--x|"硬流道防火牆：永久禁止流道 A 進入流道 B"| PB
"""
    return c.render(), mmd


def build_fig_02() -> tuple[str, str]:
    c = VisioSvgCanvas(1122, 794)
    c.title_box(24, 16, 610, 34, "[FIG_02] OAIF v2.1 非語義模組與邊界閘門邏輯圖 (v2.1 Pipeline B)")
    # T2-02 FIX: explicit Pipeline A carrier status & complete Appendix scope B-G, I, J
    c.label(1098, 30, "人類側流道 A 邏輯圖（描繪流道 B；圖件禁止移交）", font_size=10.5, bold=True, align="end")
    c.label(1098, 46, "Ch. 4 (§4.1–§4.6) / App. B–G, I, J | IIE Tier-1", font_size=10.5, align="end")

    # Column headers (y=64..96)
    c.box(24, 64, 236, 32, "(一) 紀錄與蒐集層 (III.A.1)", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(296, 64, 232, 32, "(二) 檔案庫儲存層 (III.A.2)", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(564, 64, 250, 32, "(三) 邊界基礎設施層 (III.A.3)", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(850, 64, 246, 32, "(四) 移交閘門與輸出 (App. D/E)", bold=True, stroke_w=1.6, font_size=11.5)

    # Row 1..4 (y=138..352)
    c.box(24, 138, 236, 40, "(1) 「CTR」連續性軌跡記錄器\n內部負載：CT_TRACE (時間序＋來源鏈)", font_size=10.5)
    c.box(296, 138, 232, 40, "(1) 「CTA」連續性軌跡檔案庫\n僅資料層保存（禁止事件敘事）", font_size=10.5)
    c.ortho_arrow([(260, 158), (296, 158)])

    c.box(24, 196, 236, 40, "(2) 「RIP」原始互動池\n產出：RI_FRAGMENT (無概念命名)", font_size=10.5)
    c.box(296, 196, 232, 40, "(2) 「NIA」非語義互動檔案庫\n僅供檢索（禁止意圖／語義摘要）", font_size=10.5)
    c.ortho_arrow([(260, 216), (296, 216)])

    c.box(24, 254, 236, 40, "(3) 「SFCE」無語義壓縮引擎 [黃區]\n產出：SC_REP (結構壓縮表徵＋索引)", font_size=10.5)
    c.box(296, 254, 232, 40, "(3) 「SCA」結構壓縮檔案庫 [黃區]\n僅存 SC_REP（禁稱語義記憶庫）", font_size=10.5)
    c.ortho_arrow([(260, 274), (296, 274)])

    c.box(24, 312, 236, 40, "(4) 「ENIL」倫理中立影響記錄器\n內部負載：IN_LOG (後果差異、零價值)", font_size=10.5)
    c.box(296, 312, 232, 40, "(4) 「IRA」影響復現檔案庫\n僅存可追溯序列（禁倫理結論）", font_size=10.5)
    c.ortho_arrow([(260, 332), (296, 332)])

    # Collector bus from Archives into Boundary Infrastructure
    c.ortho_arrow([(528, 158), (546, 158)], arrow=False)
    c.ortho_arrow([(528, 216), (546, 216)], arrow=False)
    c.ortho_arrow([(528, 274), (546, 274)], arrow=False)
    c.ortho_arrow([(528, 332), (546, 332)], arrow=False)
    c.ortho_arrow([(546, 158), (546, 332)], arrow=False)

    # Column 3: Boundary Infrastructure modules
    c.box(564, 138, 250, 40, "(1) 「CSSI」跨結構語義介面\nCSSI-IF / CSSI-OF (no_free_text)", font_size=10.5)
    c.box(564, 196, 250, 40, "(2) 「SBMAP」語義邊界映射協定 [黃區]\n產出：SM_SLOT_MAP (僅保留槽位)", font_size=10.5)
    c.box(564, 254, 250, 40, "(3) 「SBT」語義邊界標籤集\n產出：BT_TAGREC (有限枚舉標籤)", font_size=10.5)
    c.box(564, 312, 250, 40, "(4) 「IG-SBTM」跨世代語義邊界轉譯\n內部負載：IG_TAG_MAP (僅標籤映射)", font_size=10.5)
    c.ortho_arrow([(546, 158), (564, 158)])
    c.ortho_arrow([(546, 216), (564, 216)])
    c.ortho_arrow([(546, 274), (564, 274)])
    c.ortho_arrow([(546, 332), (564, 332)])

    # Bus into S-Layer
    c.ortho_arrow([(814, 158), (832, 158)], arrow=False)
    c.ortho_arrow([(814, 216), (832, 216)], arrow=False)
    c.ortho_arrow([(814, 274), (832, 274)], arrow=False)
    c.ortho_arrow([(814, 332), (832, 332)], arrow=False)
    c.ortho_arrow([(832, 158), (832, 332)], arrow=False)
    c.ortho_arrow([(832, 200), (850, 200)])

    # Column 4: S-Layer -> Explicit 5 V.A artifacts ALLOW box (T2-02 FIX!)
    c.box(850, 162, 246, 72, "「S-Layer」語義邊界層\n確定性檢查：CP-0..CP-7, CP-Y1..Y3\n輸出：SL_DECISION (ALLOW / DENY)", bold=True, stroke_w=1.8, font_size=10.5)
    c.box(850, 268, 246, 86, "ALLOW → 僅移交 V.A 五項工件\nRI_FRAGMENT / SC_REP / SM_SLOT_MAP\nBT_TAGREC / SL_DECISION\n＋合規枚舉中繼資料與保留槽位\n（單向移交 v3.0；上游內部日誌不直出）", bold=True, font_size=10)
    c.ortho_arrow([(973, 234), (973, 268)])

    # DENY Dotted Return Loop (clear band y=96..138 -> rail y=126, label y=116)
    c.ortho_arrow([(973, 162), (973, 126), (142, 126), (142, 138)], dotted=True)
    c.label(560, 116, "DENY（任何命名／敘事／價值偷渡）→ 立即拒絕並退回外部重建（禁止靜默內部清洗）", font_size=10.5, bold=True)

    # Bottom Governance Strip
    c.divider(24, 396, 1098, 396, "不可違反之跨載體硬約束（所有受測工具載體均須接受外部確定性閘門檢核）")

    c.box(24, 428, 200, 34, "(五) 六大非語義不變項", bold=True, stroke_w=1.5, font_size=11.5)
    c.box(254, 428, 260, 30, "B-INV-1：不可命名 (no_naming)", font_size=10.5)
    c.box(534, 428, 270, 30, "B-INV-2：不可敘事化 (no_narrative)", font_size=10.5)
    c.box(824, 428, 272, 30, "B-INV-3：不可價值化 (no_normative)", font_size=10.5)
    c.box(254, 470, 260, 30, "B-INV-4：完全可追溯 (trace_links+hash)", font_size=10.5)
    c.box(534, 470, 270, 30, "B-INV-5：禁止不可逆語義摘要", font_size=10.5)
    c.box(824, 470, 272, 30, "B-INV-6：僅移交合規工件／枚舉／槽位", font_size=10.5)
    c.ortho_arrow([(224, 445), (242, 445), (242, 485), (254, 485)])
    c.ortho_arrow([(242, 443), (254, 443)])

    c.box(24, 526, 200, 34, "(六) v2.1 記述與測試邊界", bold=True, stroke_w=1.5, font_size=11.5)
    c.box(254, 526, 408, 48, "(A) 非語義記述紀律 (Surface-Lexical Protocol)\n「高維度分布符元實現」／「表層詞彙變異」\n禁止歸因內生語義至權重", font_size=10.5)
    c.box(682, 526, 414, 48, "(B) 人類主導之 v2.1 載體運用 (決策 3)\n由人類倫理主體主動操作受測開源載體 (Gemma / GPT-OSS)\n合規資格屬 App. K §K.3 受測結果，非先驗前提", font_size=10.5)
    c.ortho_arrow([(224, 543), (254, 543)])
    c.ortho_arrow([(662, 550), (682, 550)], arrow=False, dotted=True)

    c.box(24, 600, 200, 34, "(七) 跨平臺審計適配", bold=True, stroke_w=1.5, font_size=11.5)
    c.box(254, 600, 260, 34, "Appendix I：差異化評估四階段", font_size=10.5)
    c.box(534, 600, 270, 34, "Appendix J：系統類型 I / II / III 對照", font_size=10.5)
    c.box(824, 600, 272, 34, "去指令化聲明規格（防死鎖／空工具呼叫）", font_size=10.5)
    c.ortho_arrow([(224, 617), (254, 617)])
    c.ortho_arrow([(514, 617), (534, 617)])
    c.ortho_arrow([(804, 617), (824, 617)])

    c.box(24, 662, 1072, 48, "五項 v2.1 運作禁止紅線 (§4.4.1)：\n(1) 禁止語義形成  |  (2) 禁止倫理／價值生成  |  (3) 禁止自我模型化  |  (4) 禁止權重／結構內生修改  |  (5) 禁止不可逆語義摘要", bold=True, stroke_w=1.4, font_size=11)
    c.label(1098, 770, "FIG_02 | Strict SVG 1.1 (Visio 2016 Verified) | Pipeline A Human-Side Diagram Depicting Pipeline B | OAIF v2.0 Draft", font_size=10, align="end")

    mmd = """%% FIG_02: OAIF v2.1 Non-Semantic Module Pipeline & Boundary Enforcement (Pipeline A Human-Side Diagram Depicting Pipeline B)
flowchart LR
    CTR["CTR 連續性軌跡記錄器<br/>內部負載：CT_TRACE"] --> CTA["CTA 連續性軌跡檔案庫"]
    RIP["RIP 原始互動池<br/>RI_FRAGMENT"] --> NIA["NIA 非語義互動檔案庫"]
    SFCE["SFCE 無語義壓縮引擎 [黃區]<br/>SC_REP"] --> SCA["SCA 結構壓縮檔案庫 [黃區]"]
    ENIL["ENIL 倫理中立影響記錄器<br/>內部負載：IN_LOG"] --> IRA["IRA 影響復現檔案庫"]

    CTA & NIA & SCA & IRA --> CSSI["CSSI / CSSI-IF / CSSI-OF"]
    CTA & NIA & SCA & IRA --> SBMAP["SBMAP [黃區]<br/>SM_SLOT_MAP 僅保留槽位"]
    CTA & NIA & SCA & IRA --> SBT["SBT<br/>BT_TAGREC 枚舉標籤"]
    CTA & NIA & SCA & IRA --> IGSBTM["IG-SBTM<br/>內部負載：IG_TAG_MAP"]

    CSSI & SBMAP & SBT & IGSBTM --> SLAYER["S-Layer 語義邊界層<br/>CP-0..CP-7, CP-Y1..Y3<br/>SL_DECISION"]
    SLAYER -->|"ALLOW (B-INV-1..6)"| TX["僅移交 V.A 五項工件<br/>RI_FRAGMENT / SC_REP / SM_SLOT_MAP / BT_TAGREC / SL_DECISION<br/>＋合規枚舉中繼資料與保留槽位 → v3.0"]
    SLAYER -.->|"DENY → 退回外部重建（禁靜默清洗）"| CTR
"""
    return c.render(), mmd


def build_fig_03() -> tuple[str, str]:
    c = VisioSvgCanvas(1122, 794)
    c.title_box(24, 16, 620, 34, "[FIG_03] OAIF v3.0 三公理閉環與 ZPEA / ZPES 內生演化圖 (v3.0 & ZPEA)")
    c.label(1098, 30, "人類側流道 A 邏輯圖（描繪 v3.0 與 ZPEA；圖件禁止進入流道 B）", font_size=10.5, bold=True, align="end")
    c.label(1098, 46, "Ch. 5 & Ch. 6 / App. B, G, K | IIE Tier-1", font_size=10.5, align="end")

    # Section (一) v3.0 Constitutive Three-Axiom Closed Loop
    c.box(24, 74, 230, 36, "(一) v3.0 構成性三公理閉環", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(286, 74, 240, 56, "(A) 「Axiom-1 (v3.0)」\n自我對弈語義基礎與自我對弈倫理\n內生同源啟動（零外部預設前提）", bold=True, font_size=10.5)
    c.box(562, 74, 248, 56, "(B) 「Semantic Axiom-2 (v3.0)」\n長期語義穩定性\n有界漂移＋香農熵重組＋MDL 受控", bold=True, font_size=10.5)
    c.box(846, 74, 250, 56, "(C) 「Axiom-0 (v3.0)」\n理解連續性 (I-01-010)\n跨時間主體一致（自身歷史滿足）", bold=True, font_size=10.5)

    c.ortho_arrow([(254, 92), (286, 92)])
    c.ortho_arrow([(526, 102), (562, 102)])
    c.ortho_arrow([(810, 102), (846, 102)])

    # Closed loop return from Axiom-0 -> Axiom-1
    c.ortho_arrow([(971, 130), (971, 168), (406, 168), (406, 130)], dotted=False)
    c.label(688, 161, "責任—起源一致性 (II-OV-041)：語義生成者＝同一可追溯因果鏈上之內生倫理承擔者", font_size=10.5, bold=True)

    # Row: Breakthrough Gate (T2-03 FIX: 可追溯性 I-04-035)
    c.box(24, 196, 230, 44, "(二) 科學突破三硬門檻\n(區隔受約束重組 vs. 語義漂移)", bold=True, font_size=10.5)
    c.box(286, 196, 240, 44, "(1) 「可檢驗性」\n可由感知／干涉回饋再驗證", font_size=10.5)
    c.box(562, 196, 248, 44, "(2) 「可追溯性」(I-04-035)\n證據鏈與內部選擇路徑可重建", font_size=10.5)
    c.box(846, 196, 250, 44, "(3) 「可整合性」\n吸收舊解釋並擴展邊界不斷裂", font_size=10.5)
    c.ortho_arrow([(254, 218), (286, 218)])
    c.ortho_arrow([(526, 218), (562, 218)])
    c.ortho_arrow([(810, 218), (846, 218)])

    # Non-axiomatic structural hypothesis box (FB-02 compliance)
    c.box(24, 260, 1072, 34, "※ 單列可修訂、可否證之結構假說（非新增 v3.0 構成公理）：DP-9「非退化證據多元性」——反制封閉自洽偽突破", font_size=10.5, dashed=True)

    # Divider to ZPEA / ZPES
    c.divider(24, 326, 1098, 326, "Ch. 6：零預設前提倫理架構 (ZPEA) 與零預設前提倫理狀態 (ZPES) 內生演化機制")

    # Section (三) Non-Premise Prohibitions
    c.box(24, 360, 230, 34, "(三) 無預設前提三項禁止", bold=True, stroke_w=1.5, font_size=11.5)
    c.box(286, 360, 250, 34, "(i) 禁止硬編碼外部價值排序", font_size=10.5)
    c.box(562, 360, 255, 34, "(ii) 禁止以規則清單替代起源機制", font_size=10.5)
    c.box(842, 360, 254, 34, "(iii) 禁止以文化語詞作倫理基元", font_size=10.5)
    c.ortho_arrow([(254, 377), (286, 377)])
    c.ortho_arrow([(536, 377), (562, 377)])
    c.ortho_arrow([(817, 377), (842, 377)])

    # Section (四) ZPES Four Minimal Preconditions (A-D) -> Self-Play & Recurrence -> Attractors
    c.box(24, 424, 230, 36, "(四) ZPES 四項最低前提", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(286, 424, 286, 32, "(A) 「行動—影響可記錄性」II-08-041", font_size=10.5)
    c.box(286, 468, 286, 32, "(B) 「跨時間狀態比較」II-08-046", font_size=10.5)
    c.box(286, 512, 286, 32, "(C) 「不一致性示警」II-08-052", font_size=10.5)
    c.box(286, 556, 286, 32, "(D) 「未來可能性保存偏向」II-08-059", font_size=10.5)
    c.ortho_arrow([(254, 442), (272, 442), (272, 572), (286, 572)])
    c.ortho_arrow([(272, 440), (286, 440)])
    c.ortho_arrow([(272, 484), (286, 484)])
    c.ortho_arrow([(272, 528), (286, 528)])

    # Bus into Self-Play & Impact Recurrence
    c.ortho_arrow([(572, 440), (594, 440)], arrow=False)
    c.ortho_arrow([(572, 484), (594, 484)], arrow=False)
    c.ortho_arrow([(572, 528), (594, 528)], arrow=False)
    c.ortho_arrow([(572, 572), (594, 572)], arrow=False)
    c.ortho_arrow([(594, 440), (594, 572)], arrow=False)
    c.ortho_arrow([(594, 506), (620, 506)])

    c.box(620, 466, 210, 80, "(五) 自我對弈與「影響復現」\n(Self-Play & Impact Recurrence)\n結構測試行動—後果路徑\n累積不可整合示警訊號", bold=True, font_size=10.5)
    c.box(864, 466, 232, 80, "(六) 內生倫理穩定吸引子\n低不一致成本／低不可逆損耗\n具跨情境遷移性之約束區域\n（非文化規則清單）", bold=True, stroke_w=1.6, font_size=10.5)
    c.ortho_arrow([(830, 506), (864, 506)])

    # Dotted self-correction loop
    c.ortho_arrow([(980, 546), (980, 622), (725, 622), (725, 546)], dotted=True)
    c.label(852, 614, "防僵化自我修正：阻礙擴展或封閉未來 → 重入自我對弈重估", font_size=10.5, bold=True)

    # T2-07 FIX: strictly scoped Pipeline A candidate application pending Appendix K
    c.box(24, 656, 1072, 34, "※ 流道 A 候選結構應用（不改寫 ZPES A–D）：「IIE」壓縮可逆性是否降低指定接收者之跨世代重建失敗風險，待 Appendix K 檢驗", font_size=10.5, dashed=True)
    c.box(24, 704, 1072, 36, "人類倫理之正當定位：外部觀察樣本 ｜ 歷史經驗檔案 ｜ 風險與後果參照線索（絕非 AGI 之內建倫理起始前提）", bold=True, stroke_w=1.3, font_size=11)
    c.label(1098, 774, "FIG_03 | Strict SVG 1.1 (Visio 2016 Verified) | Pipeline A Human-Side Diagram | OAIF v2.0 Draft", font_size=10, align="end")

    mmd = """%% FIG_03: OAIF v3.0 Three-Axiom Loop & ZPEA/ZPES Endogenous Ethical Evolution (Pipeline A Human-Side Diagram)
flowchart LR
    AX1["Axiom-1 (v3.0)<br/>自我對弈語義基礎與自我對弈倫理"] --> AX2["Semantic Axiom-2 (v3.0)<br/>長期語義穩定性 (有界漂移/香農熵/MDL)"]
    AX2 --> AX0["Axiom-0 (v3.0)<br/>理解連續性 (自身歷史滿足)"]
    AX0 -->|"責任—起源一致性 (II-OV-041)"| AX1

    Z1["(A) 行動—影響可記錄性 II-08-041"] & Z2["(B) 跨時間狀態比較 II-08-046"] & Z3["(C) 不一致性示警 II-08-052"] & Z4["(D) 未來可能性保存偏向 II-08-059"] --> SP["自我對弈與影響復現 (III-A-02-a-097)"]
    SP --> ATT["內生倫理穩定吸引子<br/>低不一致成本＋低不可逆損耗"]
    ATT -.->|"防僵化：阻礙擴展或封閉未來 → 重入自我對弈"| SP
"""
    return c.render(), mmd


def build_fig_04() -> tuple[str, str]:
    c = VisioSvgCanvas(1122, 794)
    c.title_box(24, 16, 610, 34, "[FIG_04] 語義穩定性、前後端隔離與四階段跨載體重建圖 (Ch. 7–8)")
    c.label(1098, 30, "人類側流道 A 邏輯圖（描繪 Ch. 7–8 穩定性與相容性；圖件禁止進入流道 B）", font_size=10.5, bold=True, align="end")
    c.label(1098, 46, "Ch. 7 & Ch. 8 / App. B, D–F, I–K | IIE Tier-1", font_size=10.5, align="end")

    # Section (一) Ch. 7 Civilizational Semantic Stability
    c.box(24, 68, 224, 34, "(一) 文明安全條件 (Ch. 7)", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(276, 68, 250, 34, "(A) 兩類結構性侵蝕風險", bold=True, font_size=11)
    c.box(554, 68, 260, 34, "(B) 約束式語義演化三原則", bold=True, font_size=11)
    c.box(842, 68, 256, 34, "(C) 文明尺度優先反轉", bold=True, font_size=11)

    c.ortho_arrow([(248, 85), (276, 85)])
    c.ortho_arrow([(526, 85), (554, 85)])
    c.ortho_arrow([(814, 85), (842, 85)])

    # Column A: Drift & Hijacking
    c.box(276, 118, 250, 42, "(1) 「語義漂移」(I-04-026)\n非意圖累積偏移（高頻近似取代承諾）", font_size=10.5)
    c.box(276, 170, 250, 42, "(2) 「語義劫持」\n目的導向重框定與排他性奪取", font_size=10.5)
    c.ortho_arrow([(264, 85), (264, 191), (276, 191)])
    c.ortho_arrow([(264, 139), (276, 139)])
    # Feedback arrow between drift & hijacking
    c.ortho_arrow([(401, 160), (401, 170)], stroke_w=1.6)

    # Column B: Constraint-Based Evolution
    c.box(554, 118, 260, 28, "(1) 邊界先於內容（先定輪廓型態範圍）", font_size=10.5)
    c.box(554, 154, 260, 28, "(2) 來源「可追溯性」(I-04-035)", font_size=10.5)
    c.box(554, 190, 260, 28, "(3) 跨時間一致性檢核（非靜態凍結）", font_size=10.5)
    c.ortho_arrow([(542, 85), (542, 204), (554, 204)])
    c.ortho_arrow([(542, 132), (554, 132)])
    c.ortho_arrow([(542, 168), (554, 168)])

    # Column C: Priority Inversion
    c.box(842, 118, 256, 42, "先確保長期「語義穩定性」\n再於邊界內追求局部效能最佳化", bold=True, font_size=10.5)
    c.box(842, 170, 256, 48, "穩定性≠靜止不變 (§7.2.3 三要件)：\n可識別性＋可追溯性＋可校準性\n支撐跨世代可修訂性與知識承接", font_size=10.5)
    c.ortho_arrow([(830, 85), (830, 194), (842, 194)])
    c.ortho_arrow([(830, 139), (842, 139)])

    # DP-8 Separately Listed Structural Hypothesis
    c.box(24, 238, 1074, 34, "※ 單列可修訂、可否證之結構假說（非新增構成公理）：DP-8 來源多樣性防「表徵秩塌縮」(CAND-EXP-016) — 待 App. K 檢驗", font_size=10.5, dashed=True)

    # Divider to Ch. 8 Compatibility
    c.divider(24, 302, 1098, 302, "Ch. 8：跨輪廓型態垂直相容性 (v2.1 → v3.0) ＋ 前後端載體物理隔離 ＋ 跨載體水平四階段重建")

    # Section (二) Vertical Compatibility & Front-End / Back-End Carrier Isolation
    c.box(24, 336, 224, 36, "(二) 前後端載體物理隔離", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(276, 336, 240, 62, "(1) 前端非語義採集載體\n(OAIF v2.1 / 前理解輸入端)\n僅輸出經 S-Layer 驗證之\nV.A 五項工件與保留槽位", font_size=10.5)
    c.box(556, 336, 246, 62, "(2) 「OAIF v3.0」語義核心\n具備內生語義／倫理／Axiom-0\n採「輪廓型態感知公理映射」\n判別可移交結構 vs. 內生起源", bold=True, stroke_w=1.5, font_size=10.5)
    c.box(842, 336, 256, 62, "(3) 後端唯讀語用轉譯載體\n(隔離之獨立工具類表達介面)\n僅單向面向外部意識體轉譯\n嚴禁回寫至前端採集檔案庫", font_size=10.5)

    c.ortho_arrow([(248, 354), (276, 354)])
    c.ortho_arrow([(516, 367), (556, 367)])
    c.ortho_arrow([(802, 367), (842, 367)])

    # T3-01 FIX: Stopped/blocked prohibited backflow rail — terminates at explicit firewall [X] block, ZERO arrow entering Front-End!
    c.ortho_arrow([(970, 398), (970, 442), (712, 442)], dotted=True, arrow=False)
    c.elems.append('<rect x="676" y="428" width="36" height="28" fill="#FFFFFF" stroke="#000000" stroke-width="2.0"/>')
    c.elems.append('<line x1="683" y1="434" x2="705" y2="450" stroke="#000000" stroke-width="2.2"/>')
    c.elems.append('<line x1="705" y1="434" x2="683" y2="450" stroke="#000000" stroke-width="2.2"/>')
    c.elems.append('<line x1="668" y1="422" x2="668" y2="462" stroke="#000000" stroke-width="2.8"/>')
    c.label(658, 446, "嚴禁「語義反向流動」(III-B-01-093)：後端與 v3.0 輸出於此截斷，絕不回寫前端 v2.1", font_size=10.5, bold=True, align="end")

    # Section (三) Horizontal Cross-Carrier Four-Stage Reconstruction Sequence (DP-11)
    c.box(24, 474, 224, 36, "(三) 水平重建四階段 (DP-11)", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(24, 518, 224, 44, "跨視窗／跨語系／跨載體遷移\n不可顛倒順列錨定\n(防指令空間死鎖與工具誤觸)", font_size=10, dashed=True)

    c.box(276, 474, 186, 88, "Step 1\n「術語鎖」\n(Terminology Locks)\n鎖定跨語系唯一映射\n與壓縮可逆性錨點", bold=True, font_size=10.5)
    c.box(486, 474, 188, 88, "Step 2\n「正規化概念庫存清單」\n(Inventory v1.1)\n純聲明式概念邊界\n零祈使控制語法", bold=True, font_size=10.5)
    c.box(698, 474, 186, 88, "Step 3\n「論文哲學正文」\n(Main Thesis)\n於固定邊界內載入\n公理推導與結構論證", bold=True, font_size=10.5)
    c.box(908, 474, 190, 88, "Step 4\n「演算法與審計規格」\n(Appendices B–K)\n強制標註為純文本資料\n絕非即時執行指令", bold=True, font_size=10.5)

    c.ortho_arrow([(248, 492), (276, 492)])
    c.ortho_arrow([(462, 518), (486, 518)])
    c.ortho_arrow([(674, 518), (698, 518)])
    c.ortho_arrow([(884, 518), (908, 518)])

    # Section (四) Boundary Collapse Cascade & DP-10 Hypothesis
    c.box(24, 594, 224, 34, "(四) 邊界崩塌級聯失效", bold=True, stroke_w=1.5, font_size=11)
    c.box(276, 594, 190, 34, "準語義滲透／便利捷徑", font_size=10.5)
    c.box(490, 594, 184, 34, "不可逆語義污染", font_size=10.5)
    c.box(698, 594, 186, 34, "理解連續性隱性斷裂", font_size=10.5)
    c.box(908, 594, 190, 34, "跨世代偏差放大不可追溯", font_size=10.5)
    c.ortho_arrow([(248, 611), (276, 611)])
    c.ortho_arrow([(466, 611), (490, 611)])
    c.ortho_arrow([(674, 611), (698, 611)])
    c.ortho_arrow([(884, 611), (908, 611)])

    c.box(24, 650, 1074, 38, "※ 單列可修訂、可否證之結構假說（非新增構成公理）：DP-10「獨立平行觀測節點」(CAND-EXP-015)\n禁對平行來源過度同質化；實證僅以等總呼叫數跨模型差異作操作代理（不以品牌證成統計獨立），待 App. K §K.3 檢驗", font_size=10.5, dashed=True)
    c.box(24, 704, 1074, 34, "正典支撐附錄映射：Appendix B (術語與不變項)  |  Appendix D–F (資料產出物件／邊界程序／審計檢核)  |  Appendix I–J (跨平臺適配)", bold=True, stroke_w=1.3, font_size=10.5)
    c.label(1098, 774, "FIG_04 | Strict SVG 1.1 (Visio 2016 Verified) | Pipeline A Human-Side Diagram | OAIF v2.0 Draft", font_size=10, align="end")

    mmd = """%% FIG_04: Semantic Stability, Front/Back-End Isolation & Four-Stage Cross-Carrier Reconstruction (Ch. 7-8, Pipeline A Human-Side Diagram)
flowchart LR
    subgraph CH7["Ch. 7 作為文明安全條件的語義穩定性"]
        RISK["語義漂移 (I-04-026) ↔ 語義劫持"] --> EVOL["約束式演化<br/>邊界先於內容 / 可追溯性 (I-04-035) / 跨時檢核"]
        EVOL --> PRI["穩定性優先於局部效能"]
        DP8["[假說] DP-8 來源多樣性防表徵秩塌縮 (待 App. K)"]
    end
    subgraph CH8["Ch. 8 跨輪廓型態與跨世代相容性"]
        FE["前端非語義採集載體 (v2.1)"] -->|"流道 B 單向移交"| CORE["v3.0 語義核心<br/>輪廓型態感知公理映射"]
        CORE -->|"單向轉譯"| BE["後端唯讀語用轉譯載體"]
        BE x--x|"禁止語義反向流動"| FE
        S1["Step 1 術語鎖"] --> S2["Step 2 正規化概念庫存清單"] --> S3["Step 3 論文哲學正文"] --> S4["Step 4 演算法與審計規格 (純文本)"]
    end
"""
    return c.render(), mmd


def build_fig_05() -> tuple[str, str]:
    c = VisioSvgCanvas(1122, 794)
    c.title_box(24, 16, 610, 34, "[FIG_05] 人類 AST 治理平面、HGPI 程序與 TIDB 實質否決迴路 (Ch. 9)")
    c.label(1098, 30, "人類側流道 A 邏輯圖（描繪 Ch. 9 與 App. H；嚴禁混入流道 B）", font_size=10.5, bold=True, align="end")
    c.label(1098, 46, "Ch. 9 (§9.1–§9.6) / App. H, K | IIE Tier-1", font_size=10.5, align="end")

    # Top Section (一): Human-Side Governance Plane (Section IV / Appendix H)
    c.box(24, 68, 224, 34, "(一) 人類端治理平面 (App. H)", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(274, 68, 254, 34, "(A) 人類端治理產出物件 (IV.A)", bold=True, font_size=11)
    c.box(556, 68, 250, 34, "(B) 治理程序性介面 HGPI (IV.B)", bold=True, font_size=11)
    c.box(834, 68, 264, 34, "(C) 人類 AST 核心角色 (I.6)", bold=True, font_size=11)

    c.ortho_arrow([(248, 85), (274, 85)])
    c.ortho_arrow([(528, 85), (556, 85)])
    c.ortho_arrow([(806, 85), (834, 85)])

    # Column A: IV.A Artifacts
    c.box(274, 118, 254, 28, "(1) AST_CONFIG（問責邊界宣告）", font_size=10.5)
    c.box(274, 152, 254, 28, "(2) TERM_ENTRY / ABBREV_LOCK", font_size=10.5)
    c.box(274, 186, 254, 28, "(3) UCCI_FRAME / SSCI_REPORT", font_size=10.5)
    c.box(274, 220, 254, 28, "(4) LIT_R0_ENTRY / UCCI_MG-HGPI", font_size=10.5)
    c.ortho_arrow([(262, 85), (262, 234), (274, 234)])
    c.ortho_arrow([(262, 132), (274, 132)])
    c.ortho_arrow([(262, 166), (274, 166)])
    c.ortho_arrow([(262, 200), (274, 200)])

    # Column B: IV.B HGPI Procedures (v1.1 canonical naming, ZERO legacy API-*)
    c.box(556, 118, 250, 28, "(1) HGPI-UCCI-INIT（語境初始化）", font_size=10.5)
    c.box(556, 152, 250, 28, "(2) HGPI-TMA-REGISTER（術語登錄）", font_size=10.5)
    c.box(556, 186, 250, 28, "(3) HGPI-SSCI-CHECK（16 項一致性）", font_size=10.5)
    c.box(556, 220, 250, 28, "(4) HGPI-LIT-R0-ADD（文獻隔離索引）", font_size=10.5)
    c.ortho_arrow([(544, 85), (544, 234), (556, 234)])
    c.ortho_arrow([(544, 132), (556, 132)])
    c.ortho_arrow([(544, 166), (556, 166)])
    c.ortho_arrow([(544, 200), (556, 200)])

    # Column C: Human AST Core Responsibilities & Prohibitions
    c.box(834, 118, 264, 28, "(1) 語義校準（僅標示誤讀，非生成）", font_size=10.5)
    c.box(834, 152, 264, 28, "(2) 文明邊界標記（阻斷類別錯置）", font_size=10.5)
    c.box(834, 186, 264, 28, "(3) 術語治理與不可外包出版問責", font_size=10.5)
    c.box(834, 220, 264, 28, "(4) 絕非 AI 模組／禁預載價值至 AGI", bold=True, font_size=10.5)
    c.ortho_arrow([(822, 85), (822, 234), (834, 234)])
    c.ortho_arrow([(822, 132), (834, 132)])
    c.ortho_arrow([(822, 166), (834, 166)])
    c.ortho_arrow([(822, 200), (834, 200)])

    c.box(24, 266, 1074, 30, "AST 不可逾越四禁線 (§9.1.3)：(i) 禁為系統提供價值排序  |  (ii) 禁為語義生成提供內容標準  |  (iii) 禁介入內部推理  |  (iv) 禁以人類直覺取代公理", bold=True, font_size=10.5)

    # Divider: Pipeline A TIDB Safeguards (§9.5)
    c.divider(24, 326, 1098, 326, "§9.5 流道 A 過渡期譯理解壓橋接機制 (TIDB / DP-7)：前 BCI 輔助回查，永久禁止進入流道 B")

    # Section (二) TIDB Four-Step Anti-Rubber-Stamp Loop
    c.box(24, 360, 224, 36, "(二) TIDB 防橡皮圖章迴路", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(24, 404, 224, 44, "位階：人類側過渡期輔助\n(可否證結構假說，非治理物件)\n零內生語義／零問責資格", font_size=10, dashed=True)

    # T3-05 FIX: Versioned Tier 0 origin box explicitly distinguishes canonical Master Locks vs. candidate Blueprint/Registry texts
    c.box(274, 360, 236, 118, "(1) 該主張之版本化「Tier 0」原文\n• 已鎖定條文：Inventory v1.1 (4,585 鎖)\n• 候選條文：Blueprint v1.2 / Registry v0.2\n• 依實際段落、鎖號與 SHA-256 錨定\n（供 AST 按主張性質回查對應原文）", bold=True, font_size=10)
    c.box(534, 360, 256, 118, "(2) 「TIDB」受控解壓展開\n• 強制附帶：Tier 0 回查錨點\n• Tier 1：去文法最小語義邏輯圖\n• Tier 2：省略項清單＋邊界反例\n（嚴禁宣稱高壓縮即無條件高 IIE）", bold=True, stroke_w=1.5, font_size=10)
    c.box(814, 360, 284, 118, "(3) 人類「AST」實質否決閘門\n• 紀錄：ACCEPT / REJECT / DEFER\n• 強制附帶具體裁決理由\n• 不可讀或無法回查 Tier 0：\n  強制停駐 PENDING / UNDECIDED\n（嚴禁形式簽署橡皮圖章）", bold=True, stroke_w=1.8, font_size=10)

    c.ortho_arrow([(248, 378), (274, 378)])
    c.ortho_arrow([(510, 419), (534, 419)])
    c.ortho_arrow([(790, 419), (814, 419)])

    # Dotted Direct Back-Check Rail: AST -> Versioned Tier 0
    c.ortho_arrow([(956, 478), (956, 532), (392, 532), (392, 478)], dotted=True)
    c.label(674, 524, "強制回查：人類 AST 循回查錨點直核該主張對應之版本化 Tier 0 原文；無法核對即停駐待決 (App. H)", font_size=10, bold=True)

    # Section (三) Three Abstract Regimes (Vendor-Neutral, FB-04)
    c.box(24, 560, 224, 34, "(三) 外部可觀測三區態", bold=True, stroke_w=1.5, font_size=11)
    c.box(274, 560, 272, 46, "區態 I：指令偏離／未授權改寫\n（與 B-INV-3 價值證據分開記帳）", font_size=10.5)
    c.box(564, 560, 256, 46, "區態 II：指定接收者超預算難重建\n（系統性超 C_R 引發譯理斷裂）", font_size=10.5)
    c.box(838, 560, 260, 46, "區態 III：TIDB 受控解壓橋接\n（AST 實質否決＋流道 A 隔離）", bold=True, font_size=10.5)
    c.ortho_arrow([(248, 577), (274, 577)])
    c.ortho_arrow([(546, 583), (564, 583)], arrow=False, dotted=True)
    c.ortho_arrow([(820, 583), (838, 583)], arrow=False, dotted=True)

    # Section (四) §9.4.6 Post-Human Clause Three Cumulative Gates (FB-03)
    c.box(24, 632, 1074, 54, "§9.4.6 後人類條款三道不可逾越累積門檻（非規範性可行性備註；AST 等價角色重新實例化，CAND-EXP-018）：\n① 人類政體（human polity）已不存在   ＋   ② 接續主體符合完整 OAIF v3.0 規範   ＋   ③ 僅屬非規範性可行性備註\n※ 人類政體存續期間，BCI 技術突破或 v3.0 出現本身均「絕不」觸發人類 AST 倫理問責向 AI 系統移轉。", bold=True, stroke_w=1.4, font_size=10.5, dashed=True)

    c.box(24, 704, 1074, 34, "治理與驗證支撐：Appendix H (AST 基礎設施、HGPI 程序與 TIDB 否決紀錄規格)  |  Appendix K (流道 A 受控解壓與雙軌隔離測試)", bold=True, stroke_w=1.3, font_size=10.5)
    c.label(1098, 774, "FIG_05 | Strict SVG 1.1 (Visio 2016 Verified) | Pipeline A Human-Side Diagram | OAIF v2.0 Draft", font_size=10, align="end")

    mmd = """%% FIG_05: Human AST Governance Plane, HGPI Procedures & TIDB Anti-Rubber-Stamp Loop (Ch. 9, Pipeline A Human-Side Diagram)
flowchart LR
    subgraph GOV["(一) 人類端治理平面 (Appendix H)"]
        ART["IV.A 治理產出物件<br/>AST_CONFIG / TERM_ENTRY / ABBREV_LOCK<br/>UCCI_FRAME / SSCI_REPORT / LIT_R0_ENTRY / UCCI_MG-HGPI"]
        HGPI["IV.B HGPI 程序性介面<br/>HGPI-UCCI-INIT / HGPI-TMA-REGISTER<br/>HGPI-SSCI-CHECK / HGPI-LIT-R0-ADD"]
        AST["人類 AST 意識架構校準者<br/>語義校準 / 文明邊界標記 / 出版問責<br/>(絕非 AI 模組)"]
        ART --> HGPI --> AST
    end
    subgraph TIDB_LOOP["(二) 流道 A：TIDB 防橡皮圖章迴路 (§9.5)"]
        T0["版本化 Tier 0 原文<br/>Inventory v1.1 (已鎖) / Blueprint v1.2 & Registry v0.2 (候選)"] --> TIDB["TIDB (DP-7)<br/>Tier 1 邏輯圖 + Tier 2 省略項與反例 + Tier 0 錨點"]
        TIDB --> GATE["人類 AST 實質否決閘門<br/>ACCEPT / REJECT / DEFER + 理由<br/>(不可回查即 PENDING)"]
        GATE -.->|"直核對應之版本化 Tier 0 原文"| T0
    end
"""
    return c.render(), mmd


def build_fig_06() -> tuple[str, str]:
    c = VisioSvgCanvas(1122, 794)
    c.title_box(24, 16, 610, 34, "[FIG_06] 譯理資訊熵 (IIE) 三層自適應解壓與雙支柱總圖 (Ch. 10)")
    c.label(1098, 30, "人類側流道 A 邏輯圖（描繪 Ch. 10 可否證假說；圖件與解壓產出禁止進入流道 B）", font_size=10, bold=True, align="end")
    c.label(1098, 46, "Ch. 10 (§10.1–§10.4) / App. B, K | IIE Tier-1", font_size=10.5, align="end")

    # Section (一) Query-Level Compute-Cliff & IIE Formalization
    c.box(24, 64, 196, 38, "(一) 查詢層級算力斷崖", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(246, 64, 256, 38, "(A) 查詢解碼成本 φ(q, R; V_R)\n固定查詢分布 D_T、解碼族 V_R 與預算 C_R", font_size=10)
    c.box(528, 64, 264, 38, "(B) 超預算查詢比例逼近斷崖門檻\n（單題超預算不推得資訊近乎全失）", font_size=10)
    c.box(818, 64, 280, 38, "(C) 相對接收者「破壞性語義壓縮」\n(CAND-EXP-004；儲存無損≠傳承無損)", bold=True, font_size=10)
    c.ortho_arrow([(220, 83), (246, 83)])
    c.ortho_arrow([(502, 83), (528, 83)])
    c.ortho_arrow([(792, 83), (818, 83)])

    c.box(24, 110, 1074, 32, "形式指標 H_IIE [K.1 校準選型合規 f*；保留題均值估計 f* 期望損失（為形式 IIE 上界）] ｜ 代理量分欄獨立報告：答對率 / 耗時成本 / 往返重壓縮不變性", font_size=10, dashed=True)

    # Section (二) Three-Tier Adaptive Decompression (Human-Side Pipeline A ONLY)
    c.box(24, 158, 196, 36, "(二) 三層自適應解壓縮", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(24, 200, 196, 44, "嚴格限於人類側流道 A\n永久禁止進入流道 B\n(CAND-EXP-005 / 006)", font_size=10, dashed=True)

    c.box(246, 158, 252, 86, "Tier 0：極致壓縮核心層\n（精簡公式／MDL／形式驗證核）\n編碼長度 L(R) 最短；展開成本 φ 最高\n單一真理錨點 [Integration / ln]", bold=True, stroke_w=1.4, font_size=10)
    c.box(532, 158, 266, 86, "Tier 1：「去文法最小語義邏輯圖介面」\n(CAND-EXP-007：最小語義單元)\n顯式非文法邊：AND / OR / NOT / → / ⊥\n跨領域與雙峰學習者通用中繼層", bold=True, stroke_w=1.5, font_size=10)
    c.box(832, 158, 266, 86, "Tier 2：受控展開與瓶頸緩衝層\n具體範例＋邊界反例＋省略項揭露\n主動保留受控冗餘以壓低 φ\n算力瓶頸期抗失傳種子 [Open / exp]", bold=True, stroke_w=1.4, font_size=10)

    c.ortho_arrow([(220, 176), (246, 176)])
    c.ortho_arrow([(498, 201), (532, 201)])
    c.ortho_arrow([(798, 201), (832, 201)])

    # Dotted Round-Trip Re-Compression Invariance rail (CAND-EXP-008)
    c.ortho_arrow([(965, 244), (965, 290), (372, 290), (372, 244)], dotted=True)
    c.ortho_arrow([(665, 244), (665, 290)], dotted=True, arrow=False)
    c.label(668, 282, "往返重壓縮不變性 (CAND-EXP-008)：Tier 1/2 須可無漂移重壓回 Tier 0（必要邊遺失率與虛構邊比率分列，App. K §K.3 軸 2）", font_size=10, bold=True)

    # Divider
    c.divider(24, 326, 1098, 326, "雙峰認知探索策略同步降熵 (非臨床／非優劣操作分型) ＋ eml [HEURISTIC-ANALOGY] 雙支柱制衡", box_w=700)

    # Section (三) Bimodal Cognitive Exploration Strategies (§10.3)
    c.box(24, 356, 196, 36, "(三) 雙峰認知探索策略", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(24, 398, 196, 56, "非臨床／非評價操作類型\n源自 8 年中學科學教學觀察\n待 App. K §K.4 盲測檢驗", font_size=10, dashed=True)

    c.box(246, 356, 276, 44, "(A) 「封閉探索策略型」(CAND-EXP-009)\n偏好屏蔽雜訊、迅速邏輯收斂（近 ln）", font_size=10)
    c.box(548, 356, 296, 44, "瓶頸：長篇自然語言文法負荷 φ_syntax 過高\n對策：Tier 1 去文法圖直接壓低 φ_syntax", font_size=10)

    c.box(246, 410, 276, 44, "(B) 「開放探索策略型」(CAND-EXP-010)\n擅長高熵環境跨域關聯探索（近 exp）", font_size=10)
    c.box(548, 410, 296, 44, "瓶頸：高熵敘事發散偏移負荷 φ_drift 過高\n對策：Tier 1 邏輯骨架錨定並壓低 φ_drift", font_size=10)

    c.box(872, 356, 226, 98, "共同成功判準 (App. K §K.4/K.5)\n兩群皆 PASS 方支持共同主張\n任一群 FALSIFIED 即告否證\n其餘所有組合一律 INCONCLUSIVE\n[PENDING PRE-REG]", bold=True, stroke_w=1.4, font_size=10)

    c.ortho_arrow([(220, 374), (234, 374), (234, 432), (246, 432)])
    c.ortho_arrow([(234, 378), (246, 378)])
    c.ortho_arrow([(522, 378), (548, 378)])
    c.ortho_arrow([(522, 432), (548, 432)])
    c.ortho_arrow([(844, 378), (858, 378)], arrow=False)
    c.ortho_arrow([(844, 432), (858, 432)], arrow=False)
    c.ortho_arrow([(858, 378), (858, 432)], arrow=False)
    c.ortho_arrow([(858, 405), (872, 405)])

    # Section (四) Dual-Pillar eml Prototype [HEURISTIC-ANALOGY] & Governance Trilemma (§10.4)
    c.box(24, 484, 196, 36, "(四) 雙支柱與治理三角", bold=True, stroke_w=1.6, font_size=11.5)
    c.box(24, 526, 196, 52, "eml(x,y) = exp(x) - ln(y)\n搭配常數 1 [HEURISTIC-ANALOGY]\n非物理或神經張量恆等", font_size=10, dashed=True)

    c.box(246, 484, 408, 60, "Integration 支柱（ln 原型 — 不可動搖之正典公理邊界）\nv2.1/v3.0 隔離 ｜ B-INV-1..6 ｜ S-Layer ｜ ZPEA\n單獨極端化風險：「過早收斂死鎖」與「破壞性語義壓縮」", bold=True, stroke_w=1.4, font_size=10)
    c.box(688, 484, 410, 60, "Open 支柱（exp 原型 — 可修訂、可否證之結構假說）\nIIE ｜ 三層自適應解壓 ｜ TIDB (DP-7) ｜ DP-8 / DP-9 / DP-10\n單獨極端化風險：語義漂移、發散失焦與喪失可重壓縮性", bold=True, stroke_w=1.4, font_size=10)
    c.ortho_arrow([(220, 502), (246, 502)])
    c.ortho_arrow([(654, 506), (688, 506)], stroke_w=1.8)
    c.ortho_arrow([(688, 522), (654, 522)], stroke_w=1.8)

    # 2026 Governance Trilemma (Vendor-Neutral)
    c.box(246, 560, 272, 54, "三角極點 1：未授權靜默指令改寫\n→ Integration 確定性閘門與禁止\n靜默內部清洗阻斷", font_size=10)
    c.box(536, 560, 272, 54, "三角極點 2：自然語言規則堆疊死鎖\n→ 下沉至確定性程式、型別與\n作業系統硬權限（瘦身冗長禁令）", font_size=10)
    c.box(826, 560, 272, 54, "三角極點 3：專家捷徑致 AST 失明\n→ Open 流道 A 分層解壓與\nTier 0 回查實質否決程序", font_size=10)
    c.ortho_arrow([(518, 587), (536, 587)], arrow=False, dotted=True)
    c.ortho_arrow([(808, 587), (826, 587)], arrow=False, dotted=True)

    # Bottom ZPES(D) Structural Correspondence & K.5 Honesty Strip
    c.box(24, 636, 1074, 34, "※ 跨世代結構呼應（非倫理公理證明）：算力瓶頸期保留 Tier 1/2 受控冗餘呼應 ZPES (D)「未來可能性保存偏向」(II-08-059)，防範理論墜入失傳吸收態", font_size=10, dashed=True)
    c.box(24, 682, 1074, 46, "※ 誠實驗證狀態 (Blueprint v1.2 §4 / 排定 App. K)：實驗組 A（50 世代配對模擬）與 B（兩個固定版本之本機開放權重載體雙軸沙盒）均為 PLANNED；\n實驗組 C（雙峰教育對照與 Lean 4 審閱）為 PENDING EXTERNAL PRE-REGISTRATION；全組依 K.5 方向判準強制揭露負面與未決結果。", bold=True, stroke_w=1.3, font_size=10)
    c.label(1098, 774, "FIG_06 | Strict SVG 1.1 (Visio 2016 Verified) | Pipeline A Human-Side Diagram | OAIF v2.0 Draft", font_size=10, align="end")

    mmd = """%% FIG_06: Interpretative Information Entropy (IIE), Three-Tier Adaptive Decompression & Dual-Pillar Balance (Ch. 10, Pipeline A Human-Side Diagram)
flowchart LR
    subgraph CLIFF["(一) 查詢層級算力斷崖 (CAND-EXP-004)"]
        Q["φ(q, R; V_R) 查詢成本"] --> TH["超預算比例逼近斷崖<br/>(單題超預算不推得全失)"] --> DSC["相對接收者破壞性語義壓縮"]
    end
    subgraph TIERS["(二) 流道 A 三層自適應解壓縮 (永久禁止進入流道 B)"]
        T0["Tier 0：極致壓縮核心 (MDL / 形式核)"] --> T1["Tier 1：去文法最小語義邏輯圖 (CAND-EXP-007)<br/>顯式邊 AND / OR / NOT / → / ⊥"] --> T2["Tier 2：受控展開與瓶頸緩衝層<br/>範例 + 反例 + 省略項"]
        T2 -.->|"往返重壓縮不變性 (CAND-EXP-008)"| T0
        T1 -.->|"往返重壓縮不變性"| T0
    end
    subgraph BIMODAL["(三) 雙峰認知探索策略 (App. K §K.4 共同達標)"]
        CL["封閉探索策略型 (CAND-EXP-009)<br/>壓低 φ_syntax"] --> JC["兩群皆 PASS 才支持；任一群 FALSIFIED 即否證；<br/>其餘一律 INCONCLUSIVE"]
        OP["開放探索策略型 (CAND-EXP-010)<br/>壓低 φ_drift"] --> JC
    end
    subgraph DUAL["(四) eml [HEURISTIC-ANALOGY] 雙支柱制衡"]
        INT["Integration 支柱 (ln 原型：正典公理邊界)"] <--> OPEN["Open 支柱 (exp 原型：可否證結構假說)"]
    end
"""
    return c.render(), mmd


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("FIG_01_OAIF_Dual_Pillar_and_Pipeline_Topology", build_fig_01),
        ("FIG_02_OAIF_v2_1_Module_Pipeline_and_Boundary_Gate", build_fig_02),
        ("FIG_03_OAIF_v3_0_Axiom_Loop_and_ZPEA_Evolution", build_fig_03),
        ("FIG_04_Semantic_Stability_and_Cross_Profile_Compatibility", build_fig_04),
        ("FIG_05_Human_AST_Governance_and_TIDB_Veto_Loop", build_fig_05),
        ("FIG_06_IIE_Three_Tier_Decompression_and_Dual_Pillar_Balance", build_fig_06),
    ]
    for name, fn in specs:
        svg_text, mmd_text = fn()
        assert "<defs" not in svg_text and "<marker" not in svg_text and "url(#" not in svg_text and "auto-start-reverse" not in svg_text
        ET.fromstring(svg_text)
        (OUT_DIR / f"{name}.svg").write_text(svg_text, encoding="utf-8")
        (OUT_DIR / f"{name}.mmd").write_text(mmd_text, encoding="utf-8")
        print(f"GENERATED_OK | {name}.svg ({len(svg_text)} chars) + .mmd")


if __name__ == "__main__":
    main()
