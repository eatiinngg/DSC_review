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


def add_box(ax, x, y, w, h, text, fc, ec, tc=DARK, fs=10.5, fw='bold', lw=1.8, radius=0.05, zorder=3):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f'round,pad=0.01,rounding_size={radius}',
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder
    )
    ax.add_patch(box)
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
                color=tc, fontsize=fs, fontweight=fw, linespacing=1.35, zorder=zorder + 1)
    return box


def draw_bucket(ax, x, y, w, h, fill_ratio, color, bg_color, title, level_text):
    ax.add_patch(patches.Rectangle((x, y), w, h, facecolor='white', edgecolor=color, lw=2.2, zorder=3))
    fh = max(0.05, h * fill_ratio)
    ax.add_patch(patches.Rectangle((x + 0.03, y + 0.03), w - 0.06, fh - 0.04,
                                   facecolor=bg_color, edgecolor='none', zorder=4))
    ax.plot([x + 0.03, x + w - 0.03], [y + fh, y + fh], color=color, lw=2.0, zorder=5)
    ax.text(x + w / 2, y + h + 0.14, title, ha='center', va='bottom', fontsize=9.8, fontweight='bold', color=color)
    ax.text(x + w / 2, y + h / 2, level_text, ha='center', va='center', fontsize=9.5, fontweight='bold', color=DARK, zorder=6)


# ==============================================================================
# Fig P5-1: Three Buckets (Part 5 Sec 5.1)
# ==============================================================================
def make_p5_buckets():
    fig, ax = plt.subplots(figsize=(13.5, 6.8), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 7.0)
    ax.axis('off')

    ax.text(6.75, 6.65, '圖 5-1：分清楚「三個水桶」！實體 Buffer 與 RC 虛擬記帳本（理想 CBR 情境）',
            ha='center', va='center', fontsize=14.8, fontweight='bold', color=DARK)
    ax.text(6.75, 6.26, '依據原 PDF Sec 3.7.1（p.44）與 Sec 7.3（p.128）：編碼端滿時解碼端空（兩者互補）；RC 虛擬記帳本兩端各算一份、水位永遠緊跟編碼端',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    add_box(ax, 0.35, 1.35, 6.15, 4.55, '', 'white', '#CBD5E1', lw=1.6, radius=0.12, zorder=1)
    ax.text(3.42, 5.58, '時刻 ①：遇到超複雜畫面（剛花完大量 bit）', ha='center', va='center',
            fontsize=11.5, fontweight='bold', color=RED)

    draw_bucket(ax, 0.72, 2.35, 1.55, 2.35, 0.88, BLUE, '#93C5FD', 'A. 編碼端實體\nRate Buffer', '快滿了！\n(高水位)')
    draw_bucket(ax, 2.65, 2.35, 1.55, 2.35, 0.12, GREEN, '#86EFAC', 'B. 解碼端實體\nRate Buffer', '快空了！\n(低水位)')
    draw_bucket(ax, 4.58, 2.35, 1.55, 2.35, 0.88, PURPLE, '#C4B5FD', 'C. RC 虛擬記帳本\n(兩端各算一份)', '跟 A 同步\n→ 快滿！\n調高 QP 煞車')

    ax.text(3.42, 1.75, '→ 編碼端擠滿位元時，解碼端剛好快見底；\n    兩端 RC 記帳本同步看到高水位，一起把 QP 調大省 bit！',
            ha='center', va='center', fontsize=9.5, color=SLATE)

    add_box(ax, 7.00, 1.35, 6.15, 4.55, '', 'white', '#CBD5E1', lw=1.6, radius=0.12, zorder=1)
    ax.text(10.07, 5.58, '時刻 ②：遇到超好壓純色（剛省下大量 bit）', ha='center', va='center',
            fontsize=11.5, fontweight='bold', color=GREEN)

    draw_bucket(ax, 7.37, 2.35, 1.55, 2.35, 0.14, BLUE, '#93C5FD', 'A. 編碼端實體\nRate Buffer', '快空了！\n(低水位)')
    draw_bucket(ax, 9.30, 2.35, 1.55, 2.35, 0.86, GREEN, '#86EFAC', 'B. 解碼端實體\nRate Buffer', '快滿了！\n(高水位)')
    draw_bucket(ax, 11.23, 2.35, 1.55, 2.35, 0.14, PURPLE, '#C4B5FD', 'C. RC 虛擬記帳本\n(兩端各算一份)', '跟 A 同步\n→ 快空！\n調低 QP 衝畫質')

    ax.text(10.07, 1.75, '→ 編碼端快見底時，解碼端其實滿載；\n    兩端 RC 記帳本同步看到低水位，一起把 QP 調小衝高畫質！',
            ha='center', va='center', fontsize=9.5, color=SLATE)

    add_box(ax, 0.35, 0.25, 12.8, 0.85,
            '破除最大混淆：A 與 B 是「真實記憶體水位（互補關係，A + B 約為常數）」；C 是編解碼兩端各自用同一套加減公式算出的「虛擬記帳本」，\n'
            '用來決定當下 QP，不直接等於實體 SRAM 大小（實體大小還需考慮 HBlank 與多 Slice 交錯，見 Annex D.3 / G）。',
            AMBER_BG, AMBER, tc='#78350F', fs=9.6, radius=0.08)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p05_01_three_buckets.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig P5-2: Scale Stretches Compressed Ruler Back to [-8192, 0] (ge_H Fig 6-15 note added)
# ==============================================================================
def make_p5_scale():
    fig, ax = plt.subplots(figsize=(13.5, 6.7), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 6.9)
    ax.axis('off')

    ax.text(6.75, 6.55, '圖 5-2：線性轉換中 Scale 的真正任務 — 把「被 Offset 縮短的尺」重新拉回 [-8192, 0]！',
            ha='center', va='center', fontsize=14.4, fontweight='bold', color=DARK)
    ax.text(6.75, 6.16, '依據原 PDF Sec 6.8.2（p.113–115）：Offset 負責限制水位，Scale 負責避免 RC 模型的有效刻度範圍縮小（共用算例：1920 寬、8 bpp/8 bpc）',
            ha='center', va='center', fontsize=9.6, color=SLATE)

    def mx(val):
        return 2.8 + (val + 8192.0) / 8192.0 * 9.8

    stages = [
        (4.65, '① Slice 開頭\n（初始延遲期間）', -2048, '× 4.0\n(scale=32)', BLUE, BLUE_BG,
         'bufferFullness=0 加上 Offset=-2048，空桶看似已 3/4 滿！\nScale 放大 4.0 倍 → 重新拉回 -8192（精準對應「空」）。'),
        (2.90, '② Slice 中段\n（穩定壓縮期）', -8192, '× 1.0\n(scale=8)', GREEN, GREEN_BG,
         '以空桶 (bufferFullness=0) 為例，Offset=-8192 讓空桶正好落在 -8192（Scale=1.0）；\n實際若第 1 行累積正水位，Offset 會降得更負以維持整體範圍在 [-8192, 0]（見 Fig 6-15）。'),
        (1.15, '③ Slice 結尾\n（收尾壓低水位）', -3850, '× 2.1\n(逐步放大)', PURPLE, PURPLE_BG,
         '為了逼結尾水位收斂，Offset 往上升到約 -3850，空桶又縮成半滿；\nScale 逐步拉回約 2.1 倍，把可用刻度重新撐滿整個 [-8192, 0]！'),
    ]

    for y, label, empty_val, mult_txt, col, bgc, desc in stages:
        ax.text(0.30, y + 0.35, label, ha='left', va='center', fontsize=10.5, fontweight='bold', color=col)
        ax.add_patch(patches.Rectangle((mx(-8192), y + 0.15), mx(0) - mx(-8192), 0.38,
                                       facecolor='#E2E8F0', edgecolor='#94A3B8', lw=1.2, zorder=2))
        ax.add_patch(patches.Rectangle((mx(empty_val), y + 0.15), mx(0) - mx(empty_val), 0.38,
                                       facecolor=bgc, edgecolor=col, lw=2.0, zorder=3))
        ax.text(mx(-8192), y + 0.62, '-8192（空）', ha='center', va='bottom', fontsize=9.0, fontweight='bold', color=SLATE)
        ax.text(mx(0), y + 0.62, '0（滿）', ha='center', va='bottom', fontsize=9.0, fontweight='bold', color=RED)

        if empty_val > -8192:
            ax.plot([mx(empty_val), mx(empty_val)], [y + 0.08, y + 0.60], color=col, lw=2.2, zorder=5)
            ax.text(mx(empty_val), y + 0.62, f'縮短後的空點\n約 {empty_val}', ha='center', va='bottom', fontsize=8.8, fontweight='bold', color=col)
            ax.annotate('', xy=(mx(-8192) + 0.08, y + 0.34), xytext=(mx(empty_val) - 0.08, y + 0.34),
                        arrowprops=dict(arrowstyle='->', color=col, lw=2.8), zorder=6)
            ax.text((mx(-8192) + mx(empty_val)) / 2, y + 0.38, mult_txt,
                    ha='center', va='center', fontsize=9.2, fontweight='bold', color=col,
                    bbox=dict(boxstyle='round,pad=0.22', facecolor='white', edgecolor=col, lw=1.2), zorder=7)
        else:
            ax.text(mx(-4096), y + 0.34, '完整使用全部 8192 刻度（Scale = 1.0，不需拉長）',
                    ha='center', va='center', fontsize=9.5, fontweight='bold', color='#14532D', zorder=6)

        ax.text(2.8, y - 0.06, desc, ha='left', va='top', fontsize=8.9, color=SLATE, linespacing=1.32)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p05_02_scale_ruler.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig P3-1: BP Search on Previous Line, Copy on Current Line — FIXED arrow overlap!
# ==============================================================================
def make_p3_bp():
    fig, ax = plt.subplots(figsize=(13.8, 6.5), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6.8)
    ax.axis('off')

    ax.text(7.0, 6.45, '圖 3-1：區塊預測（BP）雙軌口訣 —「上一行找距離，這一行直接抄！」',
            ha='center', va='center', fontsize=14.8, fontweight='bold', color=DARK)
    ax.text(7.0, 6.06, '依據原 PDF Fig 3-6（p.37）與 Sec 6.4.2 / 6.4.4.1（p.86–88），以 hPos=0 為當前組首像素（示範 BP Vector = -10）',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    coords = list(range(-16, 3))
    cw = 0.64
    x0 = 1.45
    y_prev = 4.15
    y_curr = 2.65

    ax.text(0.20, y_prev + 0.36, '上一行\n（重建像素\n僅供比對）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=BLUE)
    ax.text(0.20, y_curr + 0.36, '目前這行\n（重建像素\n實際取值）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=RED)

    pat_colors = ['#E0E7FF', '#C7D2FE', '#A5B4FC', '#FDE68A', '#FCD34D', '#FBBF24', '#BBF7D0', '#86EFAC', '#4ADE80']

    for idx, c in enumerate(coords):
        cx = x0 + idx * cw
        if -16 <= c <= -8:
            fc_p = pat_colors[c + 16]
        elif -6 <= c <= 2:
            fc_p = pat_colors[c + 6]
        else:
            fc_p = '#F1F5F9'
        ax.add_patch(patches.Rectangle((cx, y_prev), cw, 0.72, facecolor=fc_p, edgecolor='#64748B', lw=1.1, zorder=2))
        ax.text(cx + cw / 2, y_prev + 0.36, str(c), ha='center', va='center', fontsize=8.5, fontweight='bold', color=DARK, zorder=3)

        if -10 <= c <= -8:
            fc_c = '#FED7AA'
            lbl_c = str(c)
        elif 0 <= c <= 2:
            fc_c = '#FECACA'
            lbl_c = f'P{c}\n({c})'
        else:
            fc_c = '#F8FAFC'
            lbl_c = str(c)
        ax.add_patch(patches.Rectangle((cx, y_curr), cw, 0.72, facecolor=fc_c, edgecolor='#64748B', lw=1.1, zorder=2))
        ax.text(cx + cw / 2, y_curr + 0.36, lbl_c, ha='center', va='center', fontsize=8.2, fontweight='bold', color=DARK, zorder=3)

    ref_x = x0 + 0 * cw
    cur_x = x0 + 10 * cw
    ax.add_patch(patches.Rectangle((ref_x, y_prev), 9 * cw, 0.72, facecolor='none', edgecolor=BLUE, lw=2.8, zorder=5))
    ax.add_patch(patches.Rectangle((cur_x, y_prev), 9 * cw, 0.72, facecolor='none', edgecolor=PURPLE, lw=2.8, zorder=5))

    ax.text(ref_x + 4.5 * cw, y_prev + 0.85, '參考比對窗 [-16 ～ -8]（9×1 SAD）', ha='center', va='bottom', fontsize=9.8, fontweight='bold', color=BLUE)
    ax.text(cur_x + 4.5 * cw, y_prev + 0.85, '目前比對窗 [-6 ～ +2]（9×1 SAD）', ha='center', va='bottom', fontsize=9.8, fontweight='bold', color=PURPLE)

    ax.annotate('', xy=(cur_x, y_prev + 0.82), xytext=(ref_x + 9 * cw, y_prev + 0.82),
                arrowprops=dict(arrowstyle='<->', color=BLUE, lw=2.0), zorder=6)
    ax.text(x0 + 9.5 * cw, y_prev + 1.08, '花紋最像！\n選出 Vector = -10', ha='center', va='bottom',
            fontsize=9.2, fontweight='bold', color=BLUE,
            bbox=dict(boxstyle='round,pad=0.22', facecolor=BLUE_BG, edgecolor=BLUE, lw=1.3))

    # Shallow clean red curves below y_curr=2.65 (lowest point around y=1.55) -> ZERO overlap with box at y=0.55!
    for k in range(3):
        src_x = x0 + (6 + k) * cw + cw / 2
        dst_x = x0 + (16 + k) * cw + cw / 2
        rad = 0.18 + k * 0.04
        ax.annotate('', xy=(dst_x, y_curr - 0.03), xytext=(src_x, y_curr - 0.03),
                    arrowprops=dict(arrowstyle='->', color=RED, lw=2.0, connectionstyle=f'arc3,rad={rad}'), zorder=6)

    # Bottom explanation boxes cleanly below arrows (y = 0.25 .. 1.15)
    add_box(ax, 0.45, 0.25, 5.20, 0.92,
            '邊界提醒：向量只允許 -3 ～ -10（-1/-2 還在\n'
            '同一組內沒算完；-1 只當裁判決定是否改回 MMAP）；\n'
            '且行首前幾組（hPos < 9）不會累計啟用 BP。',
            AMBER_BG, AMBER, tc='#78350F', fs=8.8, fw='normal', radius=0.07)

    add_box(ax, 6.15, 0.25, 7.40, 0.92,
            '實際取值動作（完全不靠文字傳達，兩端都算得出 Vector = -10）：\n'
            '直接複製目前這行左方 10 格的已重建像素 → P0 ← (-10)、P1 ← (-9)、P2 ← (-8)！',
            RED_BG, RED, tc='#991B1B', fs=9.5, fw='bold', radius=0.07)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p03_01_bp_search_copy.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig P4-1: SSM Funnel Shifter — FIXED to exact Part 4 table numbers & ZERO overlap!
# Table numbers:
#   開局: (0,0,0) -> +48 each -> (48,48,48)
#   Grp 0 (耗 25/10/8) -> 結束 (23,38,40)
#   Grp 1 開始前 (23,38,40): Y=23 < 36 -> 補 Y (+48 -> 71), 耗 22/12/10 -> 結束 (49,26,30)
#   Grp 2 開始前 (49,26,30): Co=26, Cg=30 < 36 -> 補 Co, Cg (+48), 耗 20/9/8 -> 結束 (29,65,70)
#   Grp 3 開始前 (29,65,70): Y=29 < 36 -> 補 Y (+48 -> 77), 耗 18/10/9 -> 結束 (59,55,61)
# ==============================================================================
def make_p4_ssm():
    fig, ax = plt.subplots(figsize=(14.0, 6.9), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 14.0)
    ax.set_ylim(0, 7.1)
    ax.axis('off')

    ax.text(7.0, 6.75, '圖 4-1：無標籤 Mux Word 如何對號入座？「誰的水位低於 36 就先補貨！」',
            ha='center', va='center', fontsize=14.6, fontweight='bold', color=DARK)
    ax.text(7.0, 6.35, '與 Part 4 4.6 節表格數值 100% 同步（8 bpc：maxSeSize=36、Mux Word=48 bit，同時缺貨固定依 Y → Co → Cg 順序補貨）',
            ha='center', va='center', fontsize=9.6, color=SLATE)

    # Legend for red dashed threshold line at top so it NEVER overlaps bars!
    ax.plot([4.6, 5.2], [5.95, 5.95], linestyle='--', color=RED, lw=2.0)
    ax.text(5.3, 5.95, '紅色虛線 ＝ 補貨門檻 36 bits（低於 36 立刻發出要貨請求，補 +48 bits）',
            ha='left', va='center', fontsize=9.4, fontweight='bold', color=RED)

    steps = [
        ('開局（初始裝填）', [0, 0, 0], [True, True, True], '三條皆 0 < 36\n依序發 Y, Co, Cg (+48)'),
        ('Grp 1 前（Grp0 耗 25/10/8）', [23, 38, 40], [True, False, False], '僅 Y=23 < 36\n只補 1 包 Y (+48)'),
        ('Grp 2 前（Grp1 耗 22/12/10）', [49, 26, 30], [False, True, True], 'Co=26, Cg=30 < 36\n依序補 Co, Cg (+48)'),
        ('Grp 3 前（Grp2 耗 20/9/8）', [29, 65, 70], [True, False, False], '僅 Y=29 < 36\n只補 1 包 Y (+48)'),
    ]

    bar_cols = ['#475569', BLUE, RED]
    bar_names = ['Y', 'Co', 'Cg']

    for si, (title, vals, reqs, note) in enumerate(steps):
        px = 0.35 + si * 3.38
        py = 2.02
        pw = 3.16
        ph = 3.68
        add_box(ax, px, py, pw, ph, '', 'white', '#CBD5E1', lw=1.4, radius=0.08, zorder=1)
        ax.text(px + pw / 2, py + ph - 0.24, title, ha='center', va='center', fontsize=9.8, fontweight='bold', color=DARK)

        cy0 = py + 1.02
        ch = 2.05
        # Red threshold line at 36/85 (max scale 85 gives plenty of top headroom)
        ty = cy0 + (36.0 / 85.0) * ch
        ax.plot([px + 0.14, px + pw - 0.14], [ty, ty], linestyle='--', color=RED, lw=1.5, zorder=4)
        # Put tiny '36' neatly on left axis outside bars
        ax.text(px + 0.14, ty + 0.03, '36', ha='left', va='bottom', fontsize=7.6, fontweight='bold', color=RED, zorder=5)

        for bi in range(3):
            bx = px + 0.44 + bi * 0.86
            bh = max(0.05, (vals[bi] / 85.0) * ch)
            low = reqs[bi]
            ec = RED if low else bar_cols[bi]
            fc = '#FECACA' if low else ('#DBEAFE' if bi == 1 else ('#E2E8F0' if bi == 0 else '#FEE2E2'))
            ax.add_patch(patches.Rectangle((bx, cy0), 0.56, bh, facecolor=fc, edgecolor=ec, lw=1.8, zorder=3))

            # Smart label placement: if value is near 36 (25..42), place inside bar or safely clear of dashed line!
            if vals[bi] >= 22 and vals[bi] <= 35:
                # Inside bar center (well below 36 line!)
                ax.text(bx + 0.28, cy0 + bh * 0.50, str(vals[bi]), ha='center', va='center',
                        fontsize=9.0, fontweight='bold', color='#991B1B', zorder=6)
            else:
                ax.text(bx + 0.28, cy0 + bh + 0.06, str(vals[bi]), ha='center', va='bottom',
                        fontsize=8.8, fontweight='bold', color=RED if low else DARK, zorder=6)

            ax.text(bx + 0.28, cy0 - 0.13, bar_names[bi], ha='center', va='top', fontsize=9.2, fontweight='bold', color=bar_cols[bi])
            if low:
                ax.text(bx + 0.28, cy0 - 0.38, '★要貨', ha='center', va='top', fontsize=7.8, fontweight='bold', color=RED)

        ax.text(px + pw / 2, py + 0.26, note, ha='center', va='center', fontsize=8.3, color=SLATE, fontweight='bold', linespacing=1.28)

    # Bottom conveyor belt
    add_box(ax, 0.35, 0.32, 13.30, 1.36, '', '#F1F5F9', SLATE, lw=1.6, radius=0.08, zorder=1)
    ax.text(0.60, 1.40, '輸送帶上實際排隊的 Mux Word（每包 48 bit，完全不需標籤，兩端水桶算法 100% 同步！）：',
            ha='left', va='center', fontsize=10.0, fontweight='bold', color=DARK)

    belt = [('Y', '#E2E8F0', '#475569'), ('Co', BLUE_BG, BLUE), ('Cg', RED_BG, RED),
            ('Y', '#E2E8F0', '#475569'), ('Co', BLUE_BG, BLUE), ('Cg', RED_BG, RED), ('Y', '#E2E8F0', '#475569')]
    for i, (lbl, fc, ec) in enumerate(belt):
        mx = 0.62 + i * 1.84
        add_box(ax, mx, 0.48, 1.56, 0.64, f'#{i+1} {lbl} (48b)', fc, ec, tc=DARK, fs=9.8, radius=0.05)
        if i < len(belt) - 1:
            ax.annotate('', xy=(mx + 1.80, 0.80), xytext=(mx + 1.58, 0.80),
                        arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p04_01_ssm_funnel.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig P4-2: Why Balance FIFO Needs 83 Groups — FIXED 1-based counting & formula link!
# ==============================================================================
def make_p4_fifo83():
    fig, ax = plt.subplots(figsize=(13.4, 5.6), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.4)
    ax.set_ylim(0, 5.8)
    ax.axis('off')

    ax.text(6.7, 5.45, '圖 4-2：為什麼 Balance FIFO 要領先存「83 組」？（極端 1 bit/group 情境推導）',
            ha='center', va='center', fontsize=14.6, fontweight='bold', color=DARK)
    ax.text(6.7, 5.06, '依據原 PDF Sec 3.7.1（p.44）與 Sec 6.7.1（p.105）：8 bpc 下 Mux Word = 48 bit、maxSeSize = 36 bit',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    def gx(g):
        return 1.75 + (g / 100.0) * 11.0

    # Top timeline: Encoder (1-based)
    y_enc = 3.70
    ax.text(0.22, y_enc + 0.28, '編碼端\n（Y 通道每組\n只產 1 bit）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=BLUE)
    ax.annotate('', xy=(13.0, y_enc), xytext=(1.70, y_enc), arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))
    add_box(ax, gx(0), y_enc + 0.12, gx(48) - gx(0) - 0.04, 0.58, '第 1 ～ 48 組\n湊滿第 1 包 (48 bit)', BLUE_BG, BLUE, fs=9.5, radius=0.05)
    add_box(ax, gx(48) + 0.04, y_enc + 0.12, gx(96) - gx(48) - 0.04, 0.58, '第 49 ～ 96 組\n湊滿第 2 包 (48 bit)', '#BFDBFE', BLUE, fs=9.5, radius=0.05)
    ax.plot([gx(96), gx(96)], [1.55, y_enc + 0.74], linestyle='--', color=BLUE, lw=1.8)
    ax.text(gx(96), y_enc + 0.80, '第 96 組完成\n第 2 包才湊滿！', ha='center', va='bottom', fontsize=9.2, fontweight='bold', color=BLUE)

    # Bottom timeline: Decoder (unified 1-based!)
    y_dec = 1.75
    ax.text(0.22, y_dec + 0.28, '解碼端\n（模擬漏斗\n水位 < 36 要貨）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=RED)
    ax.annotate('', xy=(13.0, y_dec), xytext=(1.70, y_dec), arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))
    add_box(ax, gx(0), y_dec + 0.12, gx(13) - gx(0), 0.58, '前 13 組\n剩 35b', RED_BG, RED, fs=8.8, radius=0.05)
    ax.plot([gx(13), gx(13)], [y_dec - 0.05, 3.60], linestyle='--', color=RED, lw=1.8)
    ax.text(gx(13) + 0.35, y_dec - 0.12, '第 14 組開頭（已耗 13 組，水位 48-13 = 35 < 36）\n立刻發出請求要第 2 包！', ha='left', va='top', fontsize=9.0, fontweight='bold', color=RED)

    # Gap arrow: 96 - 13 = 83
    ax.annotate('', xy=(gx(96) - 0.05, 2.86), xytext=(gx(13) + 0.05, 2.86),
                arrowprops=dict(arrowstyle='<->', color=AMBER, lw=3.0))
    add_box(ax, (gx(13) + gx(96)) / 2 - 2.45, 2.52, 4.90, 0.68,
            '編碼端必須先領先跑 96 - 13 ＝ 83 組！\n（這段期間其他通道的資料都先寄放在 Balance FIFO）',
            AMBER_BG, AMBER, tc='#78350F', fs=9.6, radius=0.07, zorder=8)

    add_box(ax, 0.45, 0.20, 12.5, 0.66,
            '兩個公式完全等價：96 - 13 ＝ 48 + 48 - (48 - 35) ＝ 48 + (36 - 1) ＝ muxWordSize + maxSeSize - 1 ＝ 83 組（× 3 像素 ＝ 249 pixel time）',
            '#F1F5F9', SLATE, tc=DARK, fs=9.4, fw='bold', radius=0.06)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p04_02_balance_fifo_83.png'), dpi=200, facecolor=BG)
    plt.close(fig)


if __name__ == '__main__':
    make_p5_buckets()
    make_p5_scale()
    make_p3_bp()
    make_p4_ssm()
    make_p4_fifo83()
    print('All 5 Batch-2 figures regenerated cleanly!')
