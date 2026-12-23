# -*- coding: utf-8 -*-
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch

OUT_DIR = r'C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\assets'
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'PMingLiU', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

BG = '#F8FAFC'
DARK = '#0F172A'
SLATE = '#334155'
MUTED = '#64748B'
RED = '#DC2626'
RED_BG = '#FEE2E2'
GREEN = '#16A34A'
GREEN_BG = '#DCFCE7'
BLUE = '#2563EB'
BLUE_BG = '#DBEAFE'
AMBER = '#D97706'
AMBER_BG = '#FEF3C7'
PURPLE = '#7C3AED'
PURPLE_BG = '#EDE9FE'


def add_box(ax, x, y, w, h, text, fc, ec, tc=DARK, fs=11, fw='bold', lw=1.8, radius=0.02, hatch=None, zorder=3):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f'round,pad=0.008,rounding_size={radius}',
        facecolor=fc, edgecolor=ec, linewidth=lw, hatch=hatch, zorder=zorder
    )
    ax.add_patch(box)
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
                color=tc, fontsize=fs, fontweight=fw, linespacing=1.35, zorder=zorder + 1)
    return box


# ==============================================================================
# Fig 1: Chunk != Line (Part 1, Sec 1.7, based on Fig 3-11 p.51)
# Fixes V4 + Suggestion 3 (split right slice, dark text on Part 2, note initial delay < 1 chunk)
# ==============================================================================
def make_fig1():
    fig, ax = plt.subplots(figsize=(13.2, 6.6), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 10.2)
    ax.set_ylim(0, 6.65)
    ax.axis('off')

    ax.text(5.1, 6.32, '圖 1-1：Chunk 不等於「那一行的壓縮結果」（2 Slices/Line 時序示意）',
            ha='center', va='center', fontsize=15, fontweight='bold', color=DARK)
    ax.text(5.1, 5.92, '依據原 PDF Fig 3-11（p.51，初始延遲小於 1 個 Chunk 之情境）：左 Slice 第 1 行必須等到「左 Chunk 2」抵達期間才解完',
            ha='center', va='center', fontsize=10.0, color=SLATE)

    # Top timeline: Bitstream arrival
    ax.text(0.22, 4.42, '位元流到貨\n（輸送帶進料）', ha='left', va='center', fontsize=11, fontweight='bold', color=DARK)
    ax.annotate('', xy=(9.85, 3.82), xytext=(1.75, 3.82),
                arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))
    ax.text(9.88, 3.82, '時間', ha='left', va='center', fontsize=9.5, color=SLATE)

    cw = 1.90
    x0 = 1.85
    chunks = [
        (x0 + 0 * cw, '左 Slice\n第 1 個 Chunk', RED_BG, RED),
        (x0 + 1 * cw, '右 Slice\n第 1 個 Chunk', GREEN_BG, GREEN),
        (x0 + 2 * cw, '左 Slice\n第 2 個 Chunk', RED_BG, RED),
        (x0 + 3 * cw, '右 Slice\n第 2 個 Chunk', GREEN_BG, GREEN),
    ]
    for cx, label, fc, ec in chunks:
        add_box(ax, cx + 0.03, 3.98, cw - 0.06, 0.88, label, fc, ec, tc=DARK, fs=10.5, radius=0.05)

    # Line time brackets above chunks (well separated from subtitle at y=5.92)
    ax.plot([x0 + 0.04, x0 + 2 * cw - 0.04], [5.08, 5.08], color=SLATE, lw=1.5)
    ax.text(x0 + cw, 5.16, '第 1 個行時間送出的資料', ha='center', va='bottom', fontsize=9.8, color=SLATE, fontweight='bold')
    ax.plot([x0 + 2 * cw + 0.04, x0 + 4 * cw - 0.04], [5.08, 5.08], color=SLATE, lw=1.5)
    ax.text(x0 + 3 * cw, 5.16, '第 2 個行時間送出的資料', ha='center', va='bottom', fontsize=9.8, color=SLATE, fontweight='bold')

    # Vertical alignment dashed guides
    for gx in [x0 + 2 * cw, x0 + 3 * cw]:
        ax.plot([gx, gx], [1.45, 3.98], linestyle='--', color='#94A3B8', lw=1.2, zorder=1)

    # Bottom timeline: Decoder pixel output
    ax.text(0.22, 2.32, '解碼器輸出\n（畫出掃描線）', ha='left', va='center', fontsize=11, fontweight='bold', color=DARK)
    ax.annotate('', xy=(9.85, 1.72), xytext=(1.75, 1.72),
                arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))
    ax.text(9.88, 1.72, '時間', ha='left', va='center', fontsize=9.5, color=SLATE)

    l2_start = x0 + 2 * cw
    r2_start = x0 + 3 * cw
    p1_w = 1.08
    p2_w = 0.82
    add_box(ax, l2_start - p1_w, 1.90, p1_w - 0.02, 0.86, '左 Slice 第 1 行\n前段 (Part 1)', '#FECACA', RED, tc=DARK, fs=9.6, radius=0.04, zorder=4)
    add_box(ax, l2_start + 0.02, 1.90, p2_w - 0.02, 0.86, '左 Slice 第 1 行\n後段 (Part 2)', '#FCA5A5', RED, tc=DARK, fs=9.6, radius=0.04, zorder=4)
    # Right slice also split into Part 1 & Part 2 aligned with r2_start
    rp1_w = r2_start - (l2_start + p2_w + 0.04)
    rp2_w = 0.82
    add_box(ax, l2_start + p2_w + 0.04, 1.90, rp1_w - 0.02, 0.86, '右 Slice 第 1 行\n前段 (同理)', '#DCFCE7', GREEN, tc=DARK, fs=9.2, radius=0.04, zorder=4)
    add_box(ax, r2_start + 0.02, 1.90, rp2_w - 0.02, 0.86, '右 Slice 第 1 行\n後段', '#86EFAC', GREEN, tc=DARK, fs=9.2, radius=0.04, zorder=4)

    # Wait / buffer delay indicator
    ax.annotate('', xy=(l2_start - p1_w - 0.04, 2.33), xytext=(x0 + 0.04, 2.33),
                arrowprops=dict(arrowstyle='<->', color=AMBER, lw=1.8))
    ax.text((x0 + l2_start - p1_w) / 2, 2.50, '緩衝等待＋前段延後\n（好和自己的後段相連）',
            ha='center', va='bottom', fontsize=9.2, color='#B45309', fontweight='bold')

    # Highlight callout arrows
    ax.annotate('關鍵！左 Slice 第 1 行後半段\n必須等到「左 Chunk 2」抵達才解得完',
                xy=(l2_start + p2_w / 2, 2.80), xytext=(l2_start + 0.85, 3.34),
                ha='center', va='center', fontsize=9.8, fontweight='bold', color='#991B1B',
                bbox=dict(boxstyle='round,pad=0.35', facecolor='#FEF2F2', edgecolor=RED, lw=1.6),
                arrowprops=dict(arrowstyle='->', color=RED, lw=1.8, connectionstyle='arc3,rad=-0.15'), zorder=10)

    # Bottom takeaway strip
    add_box(ax, 0.25, 0.22, 9.7, 0.98,
            '結論記憶：Slice 有幾行，就會送出幾個 Chunk（數量相同）；但位元先經過 Rate Buffer 再定速出貨，\n'
            '所以「第 N 個 Chunk」≠「第 N 行像素專屬的壓縮結果」！左 Slice 前段延後是為了與自己的後段連續輸出（4 Slices/Line 時甚至會等到第 3 個 Chunk，見 Annex G p.155）。',
            AMBER_BG, AMBER, tc='#78350F', fs=9.6, fw='bold', radius=0.08)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p01_01_chunk_vs_line.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig 2: Chroma Subsampling (4:4:4/4:2:2/4:2:0) -> Container (Part 2, Sec 2.2)
# Fixes V5, T5, T6, Suggestion 4 (letters inside dots + "4:4:4 不需打包")
# ==============================================================================
def make_fig2():
    fig, ax = plt.subplots(figsize=(14.2, 7.5), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 14.2)
    ax.set_ylim(0, 7.9)
    ax.axis('off')

    ax.text(7.1, 7.55, '圖 2-1：從色度次取樣（4:4:4 / 4:2:2 / 4:2:0）到 DSC「半寬容器」打包術',
            ha='center', va='center', fontsize=15, fontweight='bold', color=DARK)
    ax.text(7.1, 7.16, '依據原 PDF Table 1-6（p.24）、Fig 3-12～3-14（p.53）與 Sec 6.1（p.80）：先看 2×2 像素保留的樣本，再看兩顆像素共乘一車',
            ha='center', va='center', fontsize=10.0, color=SLATE)

    # Left panel
    add_box(ax, 0.22, 0.35, 6.15, 6.45, '', 'white', '#CBD5E1', lw=1.5, radius=0.12, zorder=1)
    ax.text(3.30, 6.48, '① 三種色度取樣格式（以 2×2 像素格為例）', ha='center', va='center',
            fontsize=12, fontweight='bold', color=DARK)

    # Legend with letter badges
    for lx, col, sym, lbl in [(1.0, '#475569', 'Y', 'Y 亮度'), (2.6, BLUE, 'b', 'Cb 藍色差'), (4.3, RED, 'r', 'Cr 紅色差')]:
        ax.scatter([lx], [6.00], s=210, color=col, zorder=5)
        ax.text(lx, 6.00, sym, ha='center', va='center', fontsize=8.0, color='white', fontweight='bold', zorder=6)
        ax.text(lx + 0.22, 6.00, lbl, va='center', fontsize=9.8, color=DARK if col == '#475569' else col, fontweight='bold')

    def draw_dot(x, y, col, sym):
        ax.scatter([x], [y], s=180, color=col, zorder=5)
        ax.text(x, y, sym, ha='center', va='center', fontsize=7.5, color='white', fontweight='bold', zorder=6)

    def draw_2x2(ox, oy, title, sub, mode):
        ax.text(ox + 0.88, oy + 2.04, title, ha='center', va='center', fontsize=11.5, fontweight='bold', color=DARK)
        cell = 0.88
        for r in range(2):
            for c in range(2):
                cx = ox + c * cell
                cy = oy + (1 - r) * cell
                rect = patches.Rectangle((cx, cy), cell, cell, facecolor='#F1F5F9', edgecolor='#94A3B8', lw=1.3, zorder=2)
                ax.add_patch(rect)
                draw_dot(cx + 0.25, cy + 0.64, '#475569', 'Y')
                if mode == '444':
                    draw_dot(cx + 0.62, cy + 0.64, BLUE, 'b')
                    draw_dot(cx + 0.44, cy + 0.26, RED, 'r')
                elif mode == '422':
                    if c == 0:
                        draw_dot(cx + 0.62, cy + 0.64, BLUE, 'b')
                        draw_dot(cx + 0.44, cy + 0.26, RED, 'r')
                elif mode == '420':
                    if r == 0 and c == 0:
                        draw_dot(cx + 0.62, cy + 0.64, BLUE, 'b')
                    if r == 1 and c == 0:
                        draw_dot(cx + 0.62, cy + 0.64, RED, 'r')
        ax.text(ox + 0.88, oy - 0.28, sub, ha='center', va='top', fontsize=9.3, color=SLATE, linespacing=1.35)

    draw_2x2(0.48, 3.25, '4:4:4', '4Y + 4Cb + 4Cr\n= 12 樣本（全保留）', '444')
    draw_2x2(2.42, 3.25, '4:2:2', '4Y + 2Cb + 2Cr\n= 8 樣本（水平減半）', '422')
    draw_2x2(4.36, 3.25, '4:2:0', '4Y + 1Cb + 1Cr\n= 6 樣本（橫直皆減半）', '420')

    add_box(ax, 0.48, 0.65, 5.62, 1.65,
            '重點提醒：\n'
            '• 4:2:0 本身代表色度在水平與垂直方向皆減半；DSC 編碼 4:2:0 時，\n'
            '  特別安排偶數行帶 Cb、奇數行帶 Cr（隔行交錯分送）。\n'
            '• 以上是「3 種取樣格式」，DSC 提供「4 種編碼模式」\n'
            '  （4:2:2 分為 Simple 4:2:2 與 Native 4:2:2 兩套作法）。',
            BLUE_BG, BLUE, tc='#1E3A8A', fs=9.2, fw='normal', radius=0.08)

    # Center arrow
    ax.annotate('', xy=(7.30, 3.65), xytext=(6.46, 3.65),
                arrowprops=dict(arrowstyle='->', color=PURPLE, lw=3.2))
    ax.text(6.88, 3.98, 'Native\n容器打包', ha='center', va='bottom', fontsize=9.8, fontweight='bold', color=PURPLE)
    ax.text(6.88, 3.35, '（4:4:4 不需打包）', ha='center', va='top', fontsize=8.4, color=MUTED)

    # Right panel
    add_box(ax, 7.42, 0.35, 6.56, 6.45, '', 'white', '#CBD5E1', lw=1.5, radius=0.12, zorder=1)
    ax.text(10.70, 6.48, '② DSC 半寬容器：「相鄰 2 顆像素坐同一台車」', ha='center', va='center',
            fontsize=12, fontweight='bold', color=DARK)

    # Native 4:2:2
    ax.text(7.68, 5.92, 'Native 4:2:2 → 4:4:4:4 容器（每車 4 位乘客，4 條子串流）',
            ha='left', va='center', fontsize=10.4, fontweight='bold', color=BLUE)
    for i in range(3):
        cx = 7.68 + i * 2.04
        add_box(ax, cx, 4.72, 1.90, 0.92,
                f'車 {i}（像素 {2*i},{2*i+1}）\nY{2*i}  Cb{i}  Cr{i}  Y{2*i+1}',
                '#EFF6FF', BLUE, tc=DARK, fs=9.2, radius=0.08)
        ax.scatter([cx + 0.42, cx + 1.48], [4.66, 4.66], s=60, color=DARK, zorder=6)

    # Native 4:2:0 (generous vertical clearance below heading!)
    ax.text(7.68, 4.12, 'Native 4:2:0 → 4:4:4 容器（每車 3 位乘客，3 條子串流）',
            ha='left', va='center', fontsize=10.4, fontweight='bold', color=PURPLE)
    ax.text(7.68, 3.35, '偶數行（帶 Cb）：', ha='left', va='center', fontsize=9.5, fontweight='bold', color=BLUE)
    for i in range(3):
        cx = 9.20 + i * 1.54
        add_box(ax, cx, 2.98, 1.44, 0.72, f'車 {i}\nY{2*i}  Y{2*i+1}  Cb{i}',
                '#EFF6FF', BLUE, tc=DARK, fs=8.8, radius=0.07)
        ax.scatter([cx + 0.32, cx + 1.12], [2.93, 2.93], s=46, color=DARK, zorder=6)

    ax.text(7.68, 2.28, '奇數行（帶 Cr）：', ha='left', va='center', fontsize=9.5, fontweight='bold', color=RED)
    for i in range(3):
        cx = 9.20 + i * 1.54
        add_box(ax, cx, 1.90, 1.44, 0.72, f'車 {i}\nY{2*i}  Y{2*i+1}  Cr{i}',
                '#FEF2F2', RED, tc=DARK, fs=8.8, radius=0.07)
        ax.scatter([cx + 0.32, cx + 1.12], [1.85, 1.85], s=46, color=DARK, zorder=6)

    add_box(ax, 7.68, 0.65, 6.02, 0.90,
            '容器關鍵效果：畫面虛擬寬度減半（pic_width / 2），\n'
            '3 台車 ＝ 6 顆實際像素 ＝ 1 個 Group → 吞吐量約可翻倍！',
            GREEN_BG, GREEN, tc='#14532D', fs=10.2, fw='bold', radius=0.08)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p02_01_chroma_and_containers.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig 3: Two Hierarchies — Fixes T1, T2, T3, T4
# ==============================================================================
def make_fig3():
    fig, ax = plt.subplots(figsize=(13.5, 7.1), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 7.45)
    ax.axis('off')

    ax.text(6.75, 7.10, '圖 1-2：兩種切法，誰包誰？「畫面怎麼切」vs「位元怎麼打包」',
            ha='center', va='center', fontsize=15, fontweight='bold', color=DARK)
    ax.text(6.75, 6.72, '依據原 PDF Fig 3-2、Fig 3-3（p.31–32）、Sec 3.5.2（p.41）與 Sec 4.3（p.67）：切勿把空間像素與位元流打包混成同一棵樹',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    # Left column
    add_box(ax, 0.35, 0.45, 5.4, 5.90, '', 'white', BLUE, lw=1.8, radius=0.12, zorder=1)
    ax.text(3.05, 6.00, '左欄：畫面空間怎麼切（由大到小）', ha='center', va='center',
            fontsize=12, fontweight='bold', color=BLUE)

    left_steps = [
        (4.98, '整張畫面 (Picture)\n例如 1920 × 1080 像素', '#DBEAFE', BLUE),
        (3.82, '切片 (Slice)\n獨立長方形小塊（例如 960 × 108）', '#E0F2FE', '#0284C7'),
        (2.66, '掃描線 (Line)\n切片內由左到右的一整行', '#ECFEFF', '#0891B2'),
        (1.50, '像素群組 (Group)\n連續 3 像素（Native 4:2:x 為 6 像素）', '#F0FDF4', GREEN),
    ]
    for idx, (y, txt, fc, ec) in enumerate(left_steps):
        add_box(ax, 0.75, y, 4.6, 0.80, txt, fc, ec, fs=10.2, radius=0.07)
        if idx < len(left_steps) - 1:
            ax.annotate('', xy=(3.05, y - 0.33), xytext=(3.05, y - 0.02),
                        arrowprops=dict(arrowstyle='->', color=SLATE, lw=2.0))

    ax.text(3.05, 0.88, '（再往下就是單顆 Pixel 與各色彩分量 Sample）',
            ha='center', va='center', fontsize=9.5, color=MUTED, style='italic')

    # Center bridge
    ax.annotate('', xy=(7.60, 3.65), xytext=(5.90, 3.65),
                arrowprops=dict(arrowstyle='->', color=AMBER, lw=3.5))
    ax.text(6.75, 4.02, '壓縮\n編碼', ha='center', va='bottom', fontsize=11.5, fontweight='bold', color='#B45309')
    add_box(ax, 5.90, 2.02, 1.70, 1.20,
            '重要提醒！\nGroup 在位元流\n裡「不是」連續\n的一段位元',
            AMBER_BG, AMBER, tc='#92400E', fs=9.0, fw='bold', radius=0.07)

    # Right column (Fixes T1, T2, T3, T4)
    add_box(ax, 7.75, 0.45, 5.4, 5.90, '', 'white', PURPLE, lw=1.8, radius=0.12, zorder=1)
    ax.text(10.45, 6.00, '右欄：位元流怎麼打包（由小到大）', ha='center', va='center',
            fontsize=12, fontweight='bold', color=PURPLE)

    right_steps = [
        (0.75, '單元 (Unit)：單一分量 1 個 Group 的編碼\n（P-mode 為 Prefix＋3 個殘差；ICH-mode 為索引）', '#F5F3FF', PURPLE),
        (1.85, '子串流 (Substream Layer)\nY / Co / Cg 三條各自排隊（Native 4:2:2 為四條）', '#EDE9FE', PURPLE),
        (2.95, '子串流多工 (SSM) → Mux Word 交錯\n（8 bpc 為 48-bit 一包，依解碼端需求順序交錯）', '#FCE7F3', '#DB2777'),
        (4.05, '切片位元流 (Slice Layer)\n經 Rate Buffer 平滑輸出', '#FEE2E2', RED),
        (5.08, '資料塊 (Chunk) → Picture Layer\n（另附 128-byte PPS 獨立於三層之外）', '#FEF3C7', AMBER),
    ]
    for idx, (y, txt, fc, ec) in enumerate(right_steps):
        add_box(ax, 8.08, y, 4.74, 0.78, txt, fc, ec, fs=9.2, radius=0.07)
        if idx < len(right_steps) - 1:
            ax.annotate('', xy=(10.45, y + 1.07), xytext=(10.45, y + 0.80),
                        arrowprops=dict(arrowstyle='->', color=SLATE, lw=2.0))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p01_02_two_trees.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig 4: Slice Padding & Error Isolation — Fixes V1, V2, V3 + Suggestions 1 & 2
# ==============================================================================
def make_fig4():
    fig, ax = plt.subplots(figsize=(13.5, 7.0), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 7.15)
    ax.axis('off')

    ax.text(6.75, 6.80, '圖 1-3：Slice 補邊規則（Padding）與傳輸錯誤隔離範圍',
            ha='center', va='center', fontsize=15, fontweight='bold', color=DARK)
    ax.text(6.75, 6.42, '範例：1366×768 切成 4 欄 × 8 列（每塊 342×100）；依據原 PDF Sec 3.9 (p.51)、Sec 6.2 (p.81)、Sec 7.7–7.8 (p.132–133)、Annex C (p.137)',
            ha='center', va='center', fontsize=9.4, color=SLATE)

    # Grid geometry (bottom padding TO SCALE: 32/100 of row_h; right 2 cols exaggerated)
    gx0, gy0 = 1.10, 0.90
    col_w = 1.92
    row_h = 0.56
    cols, rows = 4, 8
    total_w = cols * col_w            # 7.68
    total_h = rows * row_h            # 4.48
    pad_r_w = 0.48                    # exaggerated width for 2 cols
    pad_b_h = row_h * (32.0 / 100.0)  # EXACT scale: 32/100 of bottom row!

    for r in range(rows):
        for c in range(cols):
            sx = gx0 + c * col_w
            sy = gy0 + (rows - 1 - r) * row_h
            rect = patches.Rectangle((sx, sy), col_w, row_h, facecolor='#F1F5F9', edgecolor='#64748B', lw=1.1, zorder=2)
            ax.add_patch(rect)
            if r == 0 and c == 0:
                ax.text(sx + col_w / 2, sy + row_h / 2, 'Slice (0,0)\n342×100', ha='center', va='center', fontsize=8.5, color=SLATE, zorder=3)

    # Error slice at row=2, col=1
    err_x = gx0 + 1 * col_w
    err_y = gy0 + (rows - 1 - 2) * row_h
    ax.add_patch(patches.Rectangle((err_x + 0.92, err_y + 0.28), col_w - 0.92, 0.28,
                                   facecolor='#FCA5A5', edgecolor=RED, lw=1.2, hatch='xxx', zorder=4))
    ax.add_patch(patches.Rectangle((err_x, err_y), col_w, 0.28,
                                   facecolor='#FCA5A5', edgecolor=RED, lw=1.2, hatch='xxx', zorder=4))
    ax.scatter([err_x + 0.92], [err_y + 0.42], s=110, marker='X', color='#991B1B', zorder=8)
    ax.add_patch(patches.Rectangle((err_x, err_y), col_w, row_h, facecolor='none', edgecolor=RED, lw=2.4, zorder=7))

    # Right padding overlay (exaggerated)
    rp_x = gx0 + total_w - pad_r_w
    ax.add_patch(patches.Rectangle((rp_x, gy0), pad_r_w, total_h,
                                   facecolor='#DBEAFE', edgecolor=BLUE, lw=1.5, hatch='///', alpha=0.88, zorder=5))
    # Bottom padding overlay (to scale: 32/100 of row 7)
    ax.add_patch(patches.Rectangle((gx0, gy0), total_w, pad_b_h,
                                   facecolor='#FEF3C7', edgecolor=AMBER, lw=1.5, hatch='\\\\\\', alpha=0.92, zorder=6))

    # Effective picture border (1366 x 768)
    ax.add_patch(patches.Rectangle((gx0, gy0 + pad_b_h), total_w - pad_r_w, total_h - pad_b_h,
                                   facecolor='none', edgecolor=DARK, lw=2.2, zorder=8))

    # Dimension labels (V3 fixed: plenty of left margin)
    ax.annotate('', xy=(gx0 + total_w, gy0 + total_h + 0.22), xytext=(gx0, gy0 + total_h + 0.22),
                arrowprops=dict(arrowstyle='<->', color=DARK, lw=1.5))
    ax.text(gx0 + total_w / 2, gy0 + total_h + 0.30, '4 欄 × 342 = 1368 像素（原寬 1366 ＋ 右補 2 欄）',
            ha='center', va='bottom', fontsize=10, fontweight='bold', color=DARK)

    ax.annotate('', xy=(gx0 - 0.18, gy0 + total_h), xytext=(gx0 - 0.18, gy0),
                arrowprops=dict(arrowstyle='<->', color=DARK, lw=1.5))
    ax.text(gx0 - 0.56, gy0 + total_h / 2, '8 列 × 100 = 800 行\n（原高 768 ＋ 底補 32 行）',
            ha='center', va='center', rotation=90, fontsize=9.8, fontweight='bold', color=DARK)

    # Right-side callout cards + high-zorder arrows (V1 & V2 fixed!)
    add_box(ax, 9.25, 4.35, 3.95, 1.32,
            '① 右側補邊（2 欄，寬度已放大便於辨識）\n'
            '複製畫面「最右側那一欄像素」填滿，\n'
            '解碼後超過 1366 寬的部分直接丟棄。',
            BLUE_BG, BLUE, tc='#1E3A8A', fs=9.4, fw='bold', radius=0.08, zorder=10)
    ax.annotate('', xy=(rp_x + pad_r_w * 0.5, gy0 + total_h - 0.55), xytext=(9.25, 5.00),
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=2.0), zorder=15)

    add_box(ax, 9.25, 2.65, 3.95, 1.40,
            '② 錯誤隔離（紅底＋叉號斜線區）\n'
            '× 處發生 1 個 bit 傳輸錯誤：\n'
            '此 Slice 剩餘像素可能全毀，\n'
            '但周圍所有其他 Slice 完全不受影響！',
            RED_BG, RED, tc='#991B1B', fs=9.4, fw='bold', radius=0.08, zorder=10)
    ax.annotate('', xy=(err_x + col_w, err_y + 0.28), xytext=(9.25, 3.35),
                arrowprops=dict(arrowstyle='->', color=RED, lw=2.0, connectionstyle='arc3,rad=0.10'), zorder=15)

    add_box(ax, 9.25, 0.85, 3.95, 1.48,
            '③ 底部補邊（32 行，依比例繪製）\n'
            '填入各分量的「中間值 (Midpoint)」\n'
            '（8 bpc RGB：Y=0x80, Co=0x100, Cg=0x100），\n'
            '解碼後超過 768 高的部分直接丟棄。',
            AMBER_BG, AMBER, tc='#78350F', fs=9.3, fw='bold', radius=0.08, zorder=10)
    ax.annotate('', xy=(gx0 + total_w - 0.85, gy0 + pad_b_h * 0.5), xytext=(9.25, 1.45),
                arrowprops=dict(arrowstyle='->', color=AMBER, lw=2.0), zorder=15)

    ax.text(4.95, 0.36, '※ 註：右側 2 欄補邊寬度為方便辨識已刻意放大；底部 32 行（占最後一列 32%）依實際高度比例繪製。',
            ha='center', va='center', fontsize=9.2, color=MUTED)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p01_03_slice_padding_error.png'), dpi=200, facecolor=BG)
    plt.close(fig)


if __name__ == '__main__':
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    print('All 4 Batch-1 figures regenerated with V1-V5 & T1-T6 fixes!')
