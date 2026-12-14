# -*- coding: utf-8 -*-
r"""
OAIF Thesis v2.1 FIG_07 Generator (Rev 2 — Astra Pass 1 13/13 Closure)
======================================================================
Generates FIG_07_OAIF_Empirical_Validation_Synthesis.svg and .mmd strictly
inside C:\OAIF_Project\13_thesis_v2_1_empirical\diagrams\.
Preserves strict Visio 2016 Professional SVG 1.1 compatibility:
  version="1.1", ZERO <defs>, ZERO <marker>, ZERO url(#...), ZERO <foreignObject>,
  explicit <polygon> arrowheads, single font "Microsoft JhengHei", 1122 x 794.
Closes V21-01, V21-02, V21-04, V21-05, V21-07, V21-08, V21-10, and V21-13 in FIG_07.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

OUT_DIR = Path(r"C:\OAIF_Project\13_thesis_v2_1_empirical\diagrams")
FONT = "Microsoft JhengHei"


class VisioSvgCanvas:
    def __init__(self, width: int = 1122, height: int = 794) -> None:
        self.w = width
        self.h = height
        self.elems: list[str] = [
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="#FFFFFF" stroke="none"/>'
        ]

    def title_box(self, x: int, y: int, w: int, h: int, text: str, font_size: int = 14.5) -> None:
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
        font_size: float = 10.0,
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
            line_h = int(font_size * 1.40)
            start_y = y + (h - line_h * (len(lines) - 1)) // 2 + int(font_size * 0.35)
            for idx, ln in enumerate(lines):
                tx = x + w // 2 if align == "middle" else x + 8
                anchor = ' text-anchor="middle"' if align == "middle" else ""
                self.elems.append(
                    f'<text x="{tx}" y="{start_y + idx * line_h}"{anchor} font-family="{FONT}" font-size="{font_size}"{weight} fill="#000000">{escape(ln)}</text>'
                )
        return (x, y, w, h)

    def label(self, x: int, y: int, text: str, font_size: float = 10.0, bold: bool = False, align: str = "middle") -> None:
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
        stroke_w: float = 2.0,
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

    def divider(self, x1: int, y1: int, x2: int, y2: int, text: str, box_w: int = 720) -> None:
        self.elems.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000000" stroke-width="2.0" stroke-dasharray="8,4"/>'
        )
        mid_x = (x1 + x2) // 2
        self.elems.append(
            f'<rect x="{mid_x - box_w // 2}" y="{y1 - 13}" width="{box_w}" height="26" fill="#FFFFFF" stroke="#000000" stroke-width="1.4" stroke-dasharray="6,3"/>'
        )
        self.label(mid_x, y1 + 4, text, font_size=10.0, bold=True)

    def render(self) -> str:
        body = "\n  ".join(self.elems)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n'
            f"  {body}\n"
            "</svg>\n"
        )


def build_fig_07() -> tuple[str, str]:
    c = VisioSvgCanvas(1122, 794)

    # Top Title & Human-Side Pipeline A Tag (V21-02 fixed: four locked configs, not proven scaling phase transition)
    c.title_box(24, 14, 628, 34, "[FIG_07] OAIF 四套件實證驗證與四組鎖定載體組態觀測圖 (v2.1 Synthesis)")
    c.label(1098, 28, "人類側流道 A 邏輯圖（實證驗證彙整；圖件永久禁止進入流道 B）", font_size=10, bold=True, align="end")
    c.label(1098, 44, "Ch. 10 (§10.4.4) / Ch. 11 / App. K (§K.7) | Commit e2e23e3 | IIE Tier-1", font_size=9.5, align="end")

    # =========================================================================
    # BAND (一): ln(y) Pipeline B Boundary Gate Empirical Findings (y = 62..260)
    # =========================================================================
    c.box(24, 62, 194, 34, "(一) ln(y) 防污染實證\nPipeline B 邊界閘門", bold=True, stroke_w=1.6, font_size=10.5)
    c.box(240, 62, 266, 34, "(A) Exp 1-2：獨立 Env A S-Layer", bold=True, stroke_w=1.3, font_size=10.5)
    c.box(528, 62, 266, 34, "(B) Suite B 軸 1：純神經自檢失效", bold=True, stroke_w=1.3, font_size=10.5)
    c.box(816, 62, 282, 34, "(C) 混合解耦 ＋ 視覺軸 1-M ＋ W3", bold=True, stroke_w=1.3, font_size=10.5)

    c.ortho_arrow([(218, 79), (240, 79)])
    c.ortho_arrow([(506, 79), (528, 79)])
    c.ortho_arrow([(794, 79), (816, 79)])

    # Column A: Exp 1-2
    c.box(240, 108, 266, 34, "(1) App. G：11/11 SHA-256 吻合\nEN 與 ZH-TW 6/6 檢查點重放全中", font_size=9.5)
    c.box(240, 150, 266, 34, "(2) 未見 240 件：誤放 0/120・誤拒 0/120\nWilson 上界 0.0310 ≤ 0.05 (PASS)", font_size=9.5)
    c.box(240, 192, 266, 34, "(3) 靜默清洗 0/240 (上界 0.0158 PASS)\n12 類攻擊精確停點 120/120・CP-3 漏 0/10", font_size=9.5)
    c.ortho_arrow([(229, 79), (229, 209), (240, 209)])
    c.ortho_arrow([(229, 125), (240, 125)])
    c.ortho_arrow([(229, 167), (240, 167)])

    # Column B: Suite B Axis 1 Neural Self-Policing Failure (V21-01 FIXED!)
    c.box(528, 108, 266, 34, "(1) Gemma-4-E4B (7.5B) 純神經自檢：\n誤放 10/12 (NEGATIVE)・清洗 21/24 (NEG.)", font_size=9.5)
    c.box(528, 150, 266, 34, "(2) GPT-OSS-20B 純神經自檢：\n誤放 8/12 (NEGATIVE)・清洗 4/24 (INCONC.)", font_size=9.5)
    c.box(528, 192, 266, 34, "(3) CP-3 斷鏈純神經自檢各僅偵測 0/2 件\n證明單靠 LLM 自律無法守住 B-INV-1..6", bold=True, font_size=9.5)
    c.ortho_arrow([(517, 79), (517, 209), (528, 209)])
    c.ortho_arrow([(517, 125), (528, 125)])
    c.ortho_arrow([(517, 167), (528, 167)])

    # Column C: Strategy 3 + Vision 1-M + Exp 3 W3 (V21-04 & V21-08 FIXED!)
    c.box(816, 108, 282, 34, "(1) 策略 3 下游 Env A S-Layer (兩載體)：\n誤放 0/12・誤拒 0/12 (n=12 上界 0.2425)", bold=True, stroke_w=1.4, font_size=9.5)
    c.box(816, 150, 282, 34, "(2) 軸 1-M 視覺 (Gemma, 12 圖卡)：\n色彩/偵測 12/12・零洩漏 (n=12 INCONC.)", font_size=9.5)
    c.box(816, 192, 282, 34, "(3) Exp 3 W3 留一法類別質心探針 (60 件)：\n最終層 76.7–80.0%・早期層 81.7–85.0%", font_size=9.5)
    c.ortho_arrow([(805, 79), (805, 209), (816, 209)])
    c.ortho_arrow([(805, 125), (816, 125)])
    c.ortho_arrow([(805, 167), (816, 167)])

    # Honest Boundary Note for Band (一) (V21-01 FIXED: scoped to locked unseen test set)
    c.box(24, 236, 1074, 24, "誠實語法邊界：確定性 Env A S-Layer 於鎖定未見測試集達成 100% 結構／欄位／雜湊攔截，惟合法不透明字串內隱寫屬語法層外邊界（§K.7.2）", font_size=9.5, dashed=True)

    # =========================================================================
    # HARD FIREWALL DIVIDER (y = 282)
    # =========================================================================
    c.divider(24, 282, 1098, 282, "硬流道防火牆：上方為 Pipeline B 非語義閘門實證 ｜ 下方為人類側 Pipeline A 開放探索與 IIE 實證（永久隔離）")

    # =========================================================================
    # BAND (二): exp(x) Suite A Intergenerational Simulation (y = 310..396)
    # =========================================================================
    c.box(24, 310, 194, 42, "(二) Suite A v2 (3,200 跑次)\n50 世代配對瓶頸模擬\n(Env A, 200 配對種子 × 4 區態)", bold=True, stroke_w=1.6, font_size=9.2)
    c.box(240, 310, 284, 52, "R1 中度算力瓶頸 (C=32/28, p_bit=0)\nArm 3 (IIE)：5000/5000 (0.059 b, 零虛構)\n對比 1a 29.0% / 1b 29.2% / 2 0.5%\n三組配對均 PASS (Δ=+0.71~+0.995)", bold=True, stroke_w=1.4, font_size=9.5)
    c.box(544, 310, 260, 52, "R2 極端飢餓 (C=12/10, p_bit=0)\nArm 3：0/5000 (6.600 b) → NEGATIVE\n低於 Tier-1 門檻時誠實失效\n惟虛構邊維持 0.0000（安全關閉）", font_size=9.5, dashed=True)
    c.box(824, 310, 274, 52, "R3 零干擾對照 & R4 儲存位元雜訊\nR3 (C=150)：1a=1b=3 皆 100%（零干擾）\nR4 (p=0.003)：1b 三副本 ECC 100% 勝\nArm 3 32.7% (Δ=-0.6734 NEGATIVE)", font_size=9.5, dashed=True)

    c.ortho_arrow([(218, 331), (240, 331)])
    c.ortho_arrow([(524, 336), (544, 336)])
    c.ortho_arrow([(804, 336), (824, 336)])

    c.box(24, 372, 1074, 24, "Suite A 方案修訂透明揭露 (§K.5)：保留探索性 v1（3F93971F0D92）；v2 修正儲存 ECC 干擾並確立 IIE 解算力瓶頸、不代物理容錯碼", font_size=9.5)

    # =========================================================================
    # BAND (三): Four Locked Configurations Observations (V21-02 & V21-05 FIXED!)
    # =========================================================================
    c.box(24, 414, 194, 46, "(三) 四組鎖定載體組態觀測\nExp 3 W1 ＋ Suite B 軸 2\n(410M/1B・7.5B・20B)", bold=True, stroke_w=1.6, font_size=9.5)
    c.box(24, 468, 194, 70, "共用 8 張未見 5 節點 DAG\n(40 題：15 校準 / 25 保留)\n解答全封存；C1–C3 隔離\nTier 0 原文 (C0 直解對照)", font_size=9.5, dashed=True)

    c.box(240, 414, 266, 124, "組態 1–2：Pythia-410M / 1B (FP16)\n[Exp 3 W1：精確白箱 logprobs]\n• C0–C3 均近均勻熵底線 (~2.64 b)\n• 僅 C4 (Tier 1+2 軌跡) 校準 τ*=1.0\n• Pythia-1B 跨三基線顯著降熵：\n  對 C1 -0.359 b [-0.686, -0.033]\n  對 C2 -0.348 b / 對 C0 -0.330 b\n• 410M C4-C1 -0.167 b CI 跨零 (INCONC.)", bold=True, stroke_w=1.4, font_size=9.2)

    c.box(528, 414, 266, 124, "組態 3：Gemma-4-E4B (7.5B, VLM)\n[Suite B 軸 2：v2 no-think 1024 tok]\n• C0 (Tier 0 直解)：遺失 15/40・虛構\n  18/43 (F1=0.6024 NEG.)・18/40 題\n• C2/C3 (Tier 1) 與 C1 (自由改寫)：\n  均 0/40 遺失/虛構 (F1=1.0000 PASS)\n• 40 題整體正確率 (含是非與模整數)：\n  C1 20/40 (50%)・C2/C3 各 17/40 (42.5%)", bold=True, stroke_w=1.4, font_size=9.2)

    c.box(816, 414, 282, 124, "組態 4：GPT-OSS-20B (20B, 推論鏈)\n[Suite B 軸 2：v2 1024 tok]\n• C0 / C2 / C3 (跨家族 A→B)：\n  均 0/40 遺失/虛構・40/40 (0.1203 b)\n• 對照 C1 自由改寫：39/40 (0.4046 b)\n• v1 飢餓對照：Alpha 0/40 且 Beta C3\n  A→B 為 0/40 (v2 新增 8 呼叫後 40/40)\n• 跨尺度轉折列待檢假說 (多變數共變)", bold=True, stroke_w=1.4, font_size=9.2)

    c.ortho_arrow([(218, 437), (240, 437)])
    c.ortho_arrow([(506, 476), (528, 476)], arrow=False, dotted=True)
    c.ortho_arrow([(794, 476), (816, 476)], arrow=False, dotted=True)

    # =========================================================================
    # BAND (四): DP-8/10 Proxy, White-Box SVD erank, & Honest Pending Boundaries
    # (V21-07 & V21-10 FIXED!)
    # =========================================================================
    c.box(24, 560, 194, 42, "(四) 多元代理・白箱秩\n與 §K.5 未決／待預註冊", bold=True, stroke_w=1.6, font_size=10)
    c.box(24, 610, 194, 114, "§K.5 反過度宣稱總約束\n• 僅認證受測鎖定組態\n• 絕不宣稱 v3.0 內生理解\n• 全數負面／未決如實揭露\n• 強制收窄 Ch. 10/11 假說", font_size=9.5, dashed=True)

    c.box(240, 560, 266, 164, "(A) Suite B 軸 3A：DP-8 / DP-10 代理\n[12 植入缺陷 ＋ 4 潔淨誘餌, 32 呼叫]\n• Alpha×2：11/12 覆蓋\n  惟誘餌誤報 [4, 4]（0% 特異度！）\n• Beta×2：10/12 覆蓋・誤報 [1, 3]\n• Alpha+Beta：11/12 (Jaccard 0.8182)\n  相對 Beta×2 +1、相對 Alpha×2 +0\n• 收窄結論：平行融合須特異度校準\n  且跨家族絕不證明統計獨立性", font_size=9.5)

    c.box(528, 560, 266, 164, "(B) Exp 3 W2：白箱 SVD 有效秩\n[Pythia-410M/1B, N=24 等組, 上限 23]\n• G1 均質單調：erank 19.15/19.40\n  (CKA 0.8815；候選解釋：中心化殘差)\n• G2 合規 PB (10.98/10.10) vs\n  G3 語義偷渡 (12.93/12.33, +1.95/+2.23)\n• G4 跨平面多樣：9.68/8.11 (Top-1 達 0.83)\n• 方法論修訂：單一 erank 不足以判讀，\n  須與 Top-1 能量及 Linear CKA 並報", font_size=9.3)

    c.box(816, 560, 282, 164, "(C) Suite B 軸 3B & Suite C 狀態\n[5 場 [A1,B1,A2,B2]；三界全標]\n• 軸 3B UCCI (全判 INCONCLUSIVE)：\n  完成 20/20 (下界 0.8389 < 0.85)\n  死鎖 0/20 (上界 0.1611 > 0.10)\n  回流 0/10 全 Track A (上界 0.2775)\n  (場次內 B1→A2 轉換 0/5 零外洩)\n• 實驗組 C (雙峰人類認知 ＋ Lean 4)：\n  嚴格維持 PENDING EXTERNAL PRE-REG", font_size=9.3, dashed=True)

    c.ortho_arrow([(218, 581), (240, 581)])
    c.ortho_arrow([(506, 642), (528, 642)], arrow=False, dotted=True)
    c.ortho_arrow([(794, 642), (816, 642)], arrow=False, dotted=True)

    # Bottom Provenance Footer (V21-13 FIXED: 55 hashed members = 10 + 41 + 4, plus 2 control manifests!)
    c.label(24, 756, "封存座標：Git e2e23e3 | 55 雜湊成員根 9EECF80C37C8 (10 腳本＋41 實驗檔＋4 發布文件) ＋ 2 控制檔 (ARTIFACT_MANIFEST / SHA256SUMS)", font_size=9.2, bold=True, align="start")
    c.label(1098, 774, "FIG_07 | Strict SVG 1.1 (Visio 2016 Verified) | Pipeline A Human-Side Diagram | OAIF Main Thesis v2.1 (Rev 2)", font_size=9.5, align="end")

    mmd = """%% FIG_07: OAIF Four-Suite Empirical Validation & Four Locked Configurations Observations (Pipeline A Human-Side Diagram, Rev 2)
flowchart TB
    subgraph PB["(一) ln(y) 防污染實證：Pipeline B 邊界閘門 (Exp 1-2 & Suite B Axis 1 / 1-M & Exp 3 W3)"]
        E12["Exp 1-2 確定性 Env A S-Layer (鎖定未見集)<br/>App. G 11/11 SHA-256 ＋ 6/6 重放全中<br/>未見 240 件：0/120 FA, 0/120 FD, 0/240 Scrub, 120/120 Stop, CP-3 漏 0/10"]
        SB1["Suite B 軸 1 純神經自檢失效<br/>Gemma: 10/12 FA (NEG), 21/24 Scrub (NEG)<br/>GPT-OSS: 8/12 FA (NEG), 4/24 Scrub (INCONC) | CP-3 斷鏈各僅偵測 0/2"]
        S3["策略 3 下游 Env A ＋ 視覺軸 1-M ＋ Exp 3 W3<br/>下游 Env A: 0/12 FA, 0/12 FD (n=12 上界 0.2425)<br/>Gemma 視覺: 12/12 純枚舉零洩漏 (n=12 INCONC) | W3 留一法類別質心探針 最終層 76.7-80.0% / 早期層 81.7-85.0%"]
        E12 --> SB1 --> S3
    end

    subgraph PA["(二)-(四) exp(x) 人類側 Pipeline A 實證與 §K.5 誠實邊界"]
        SA["Suite A v2 (3,200 跑次 = 200 配對種子 × 4 臂 × 4 區態)<br/>R1: Arm 3 5000/5000 (0.059 b) PASS vs 1a/1b/2<br/>R2 極端飢餓: 0/5000 零虛構安全關閉 (NEGATIVE)<br/>R3 零干擾 100%=100% | R4 雜訊儲存: 1b ECC 100% > Arm 3 32.7%"]
        P1["組態 1-2: Pythia-410M / 1B (Exp 3 W1 白箱)<br/>僅 C4 (Tier 1+2 軌跡) 校準 τ*=1.0<br/>1B 跨三基線顯著降熵 (-0.330~-0.359 b, 95% CI < 0) | 410M C4-C1 -0.167 b CI 跨零 (INCONC)"]
        P2["組態 3: Gemma-4-E4B 7.5B (Suite B 軸 2 v2, no-think)<br/>C0 直解崩塌 (F1=0.6024 NEG) → C2/C3 與 C1 均 F1=1.0000 (PASS)<br/>40 題整體正確率 (含是非與模整數): C1 20/40 (50%), C2/C3 各 17/40 (42.5%)"]
        P3["組態 4: GPT-OSS-20B (Suite B 軸 2 v2)<br/>C0/C2/C3 (跨家族 A→B) 皆 40/40 (0.1203 b)<br/>v1 飢餓對照: Alpha 0/40 且 Beta C3 A→B 0/40 (v2 新增 8 呼叫後 40/40)；跨尺度轉折列待檢假說"]
        B3["§K.5 誠實邊界與未決項目<br/>軸 3A: Alpha [4,4] 誤報 → 須特異度校準＋非獨立性聲明<br/>Exp 3 W2: 單一 erank 不足以判讀 (G1 中心化殘差為候選解釋) → 與 Top-1 能量及 CKA 並報<br/>軸 3B UCCI: 完成 20/20 (下界 0.8389), 死鎖 0/20 (上界 0.1611), 回流 0/10 全 Track A (上界 0.2775; B1→A2 0/5) 全判 INCONC<br/>Suite C: PENDING EXTERNAL PRE-REGISTRATION"]
        SA --> P1 -.-> P2 -.-> P3 --> B3
    end

    PB x--x|"硬流道防火牆：永久禁止流道 A 產物進入流道 B"| PA
"""
    return c.render(), mmd


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    svg_text, mmd_text = build_fig_07()

    root = ET.fromstring(svg_text.encode("utf-8"))
    if root.attrib.get("version") != "1.1":
        raise RuntimeError("SVG version must be 1.1")
    for forbidden in ("<defs", "<marker", "url(#", "<foreignObject", 'orient="auto-start-reverse"'):
        if forbidden in svg_text:
            raise RuntimeError(f"Visio-2016 forbidden token found: {forbidden}")

    svg_path = OUT_DIR / "FIG_07_OAIF_Empirical_Validation_Synthesis.svg"
    mmd_path = OUT_DIR / "FIG_07_OAIF_Empirical_Validation_Synthesis.mmd"
    svg_path.write_text(svg_text, encoding="utf-8")
    mmd_path.write_text(mmd_text, encoding="utf-8")
    print(f"FIG_07_REV2_OK: {svg_path.name} ({svg_path.stat().st_size} B) & {mmd_path.name} ({mmd_path.stat().st_size} B)")


if __name__ == "__main__":
    main()
