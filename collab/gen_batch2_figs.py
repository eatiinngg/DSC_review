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
    # Outer tank
    ax.add_patch(patches.Rectangle((x, y), w, h, facecolor='white', edgecolor=color, lw=2.2, zorder=3))
    # Water fill
    fh = max(0.05, h * fill_ratio)
    ax.add_patch(patches.Rectangle((x + 0.03, y + 0.03), w - 0.06, fh - 0.04,
                                   facecolor=bg_color, edgecolor='none', zorder=4))
    # Water surface line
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

    # Scenario 1 (Left card): Encoder full -> Decoder empty
    add_box(ax, 0.35, 1.35, 6.15, 4.55, '', 'white', '#CBD5E1', lw=1.6, radius=0.12, zorder=1)
    ax.text(3.42, 5.58, '時刻 ①：遇到超複雜畫面（剛花完大量 bit）', ha='center', va='center',
            fontsize=11.5, fontweight='bold', color=RED)

    draw_bucket(ax, 0.72, 2.35, 1.55, 2.35, 0.88, BLUE, '#93C5FD', 'A. 編碼端實體\nRate Buffer', '快滿了！\n(高水位)')
    draw_bucket(ax, 2.65, 2.35, 1.55, 2.35, 0.12, GREEN, '#86EFAC', 'B. 解碼端實體\nRate Buffer', '快空了！\n(低水位)')
    draw_bucket(ax, 4.58, 2.35, 1.55, 2.35, 0.88, PURPLE, '#C4B5FD', 'C. RC 虛擬記帳本\n(兩端各算一份)', '跟 A 同步\n→ 快滿！\n調高 QP 煞車')

    ax.text(3.42, 1.75, '→ 編碼端擠滿位元時，解碼端剛好快見底；\n    兩端 RC 記帳本同步看到高水位，一起把 QP 調大省 bit！',
            ha='center', va='center', fontsize=9.5, color=SLATE)

    # Scenario 2 (Right card): Encoder empty -> Decoder full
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
# Fig P5-2: Scale Stretches Compressed Ruler Back to [-8192, 0] (Part 5 Sec 5.3)
# ==============================================================================
def make_p5_scale():
    fig, ax = plt.subplots(figsize=(13.5, 6.6), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 6.8)
    ax.axis('off')

    ax.text(6.75, 6.45, '圖 5-2：線性轉換中 Scale 的真正任務 — 把「被 Offset 縮短的尺」重新拉回 [-8192, 0]！',
            ha='center', va='center', fontsize=14.4, fontweight='bold', color=DARK)
    ax.text(6.75, 6.06, '依據原 PDF Sec 6.8.2（p.113–115）：Offset 負責限制水位，Scale 負責避免 RC 模型的有效刻度範圍縮小（共用算例：1920 寬、8 bpp/8 bpc）',
            ha='center', va='center', fontsize=9.6, color=SLATE)

    # Coordinate helper: map [-8192, 0] to x in [2.8, 12.6]
    def mx(val):
        return 2.8 + (val + 8192.0) / 8192.0 * 9.8

    stages = [
        (4.55, '① Slice 開頭\n（初始延遲期間）', -2048, '× 4.0\n(scale=32)', BLUE, BLUE_BG,
         'bufferFullness=0 加上 Offset=-2048，空桶看似已 3/4 滿！\nScale 放大 4.0 倍 → 重新拉回 -8192（精準對應「空」）。'),
        (2.85, '② Slice 中段\n（穩定壓縮期）', -8192, '× 1.0\n(scale=8)', GREEN, GREEN_BG,
         'Offset 降到 -8192，空桶本來就在 -8192、滿桶在 0，\n有效刻度完全撐滿，Scale 維持 1.0 倍不用拉。'),
        (1.15, '③ Slice 結尾\n（收尾壓低水位）', -3850, '× 2.1\n(逐步放大)', PURPLE, PURPLE_BG,
         '為了逼結尾水位收斂，Offset 往上升到約 -3850，空桶又縮成半滿；\nScale 逐步拉回約 2.1 倍，把可用刻度重新撐滿整個 [-8192, 0]！'),
    ]

    for y, label, empty_val, mult_txt, col, bgc, desc in stages:
        ax.text(0.30, y + 0.35, label, ha='left', va='center', fontsize=10.5, fontweight='bold', color=col)
        # Full [-8192, 0] ruler background
        ax.add_patch(patches.Rectangle((mx(-8192), y + 0.15), mx(0) - mx(-8192), 0.38,
                                       facecolor='#E2E8F0', edgecolor='#94A3B8', lw=1.2, zorder=2))
        # Compressed active region [empty_val, 0]
        ax.add_patch(patches.Rectangle((mx(empty_val), y + 0.15), mx(0) - mx(empty_val), 0.38,
                                       facecolor=bgc, edgecolor=col, lw=2.0, zorder=3))
        # Ticks
        ax.text(mx(-8192), y + 0.62, '-8192（空）', ha='center', va='bottom', fontsize=9.0, fontweight='bold', color=SLATE)
        ax.text(mx(0), y + 0.62, '0（滿）', ha='center', va='bottom', fontsize=9.0, fontweight='bold', color=RED)

        if empty_val > -8192:
            ax.plot([mx(empty_val), mx(empty_val)], [y + 0.08, y + 0.60], color=col, lw=2.2, zorder=5)
            ax.text(mx(empty_val), y + 0.62, f'縮短後的空點\n約 {empty_val}', ha='center', va='bottom', fontsize=8.8, fontweight='bold', color=col)
            # Stretch arrow back to -8192
            ax.annotate('', xy=(mx(-8192) + 0.08, y + 0.34), xytext=(mx(empty_val) - 0.08, y + 0.34),
                        arrowprops=dict(arrowstyle='->', color=col, lw=2.8), zorder=6)
            ax.text((mx(-8192) + mx(empty_val)) / 2, y + 0.38, mult_txt,
                    ha='center', va='center', fontsize=9.2, fontweight='bold', color=col,
                    bbox=dict(boxstyle='round,pad=0.22', facecolor='white', edgecolor=col, lw=1.2), zorder=7)
        else:
            ax.text(mx(-4096), y + 0.34, '完整使用全部 8192 刻度（Scale = 1.0，不需拉長）',
                    ha='center', va='center', fontsize=9.5, fontweight='bold', color='#14532D', zorder=6)

        ax.text(2.8, y - 0.06, desc, ha='left', va='top', fontsize=9.0, color=SLATE, linespacing=1.3)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p05_02_scale_ruler.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig P3-1: BP Search on Previous Line, Copy on Current Line (Part 3 Sec 3.4)
# ==============================================================================
def make_p3_bp():
    fig, ax = plt.subplots(figsize=(13.6, 5.8), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6.2)
    ax.axis('off')

    ax.text(7.0, 5.82, '圖 3-1：區塊預測（BP）雙軌口訣 —「上一行找距離，這一行直接抄！」',
            ha='center', va='center', fontsize=14.8, fontweight='bold', color=DARK)
    ax.text(7.0, 5.42, '依據原 PDF Fig 3-6（p.37）與 Sec 6.4.2 / 6.4.4.1（p.86–88），以 hPos=0 為當前組首像素（示範 BP Vector = -10）',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    # Pixel coordinates from -16 to +2 (19 cells)
    coords = list(range(-16, 3))
    cw = 0.64
    x0 = 1.45
    y_prev = 3.55
    y_curr = 1.85

    ax.text(0.20, y_prev + 0.36, '上一行\n（重建像素\n僅供比對）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=BLUE)
    ax.text(0.20, y_curr + 0.36, '目前這行\n（重建像素\n實際取值）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=RED)

    # Repeating pattern colors so user visually sees the match between [-16..-8] and [-6..+2]!
    pat_colors = ['#E0E7FF', '#C7D2FE', '#A5B4FC', '#FDE68A', '#FCD34D', '#FBBF24', '#BBF7D0', '#86EFAC', '#4ADE80']

    for idx, c in enumerate(coords):
        cx = x0 + idx * cw
        # Previous line cell
        if -16 <= c <= -8:
            fc_p = pat_colors[c + 16]
        elif -6 <= c <= 2:
            fc_p = pat_colors[c + 6]
        else:
            fc_p = '#F1F5F9'
        ax.add_patch(patches.Rectangle((cx, y_prev), cw, 0.72, facecolor=fc_p, edgecolor='#64748B', lw=1.1, zorder=2))
        ax.text(cx + cw / 2, y_prev + 0.36, str(c), ha='center', va='center', fontsize=8.5, fontweight='bold', color=DARK, zorder=3)

        # Current line cell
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

    # Highlight 9x1 reference window [-16..-8] & current window [-6..+2] on previous line
    ref_x = x0 + 0 * cw
    cur_x = x0 + 10 * cw
    ax.add_patch(patches.Rectangle((ref_x, y_prev), 9 * cw, 0.72, facecolor='none', edgecolor=BLUE, lw=2.8, zorder=5))
    ax.add_patch(patches.Rectangle((cur_x, y_prev), 9 * cw, 0.72, facecolor='none', edgecolor=PURPLE, lw=2.8, zorder=5))

    ax.text(ref_x + 4.5 * cw, y_prev + 0.85, '參考比對窗 [-16 ～ -8]（9×1 SAD）', ha='center', va='bottom', fontsize=9.8, fontweight='bold', color=BLUE)
    ax.text(cur_x + 4.5 * cw, y_prev + 0.85, '目前比對窗 [-6 ～ +2]（9×1 SAD）', ha='center', va='bottom', fontsize=9.8, fontweight='bold', color=PURPLE)

    # Search comparison double arrow
    ax.annotate('', xy=(cur_x, y_prev + 0.82), xytext=(ref_x + 9 * cw, y_prev + 0.82),
                arrowprops=dict(arrowstyle='<->', color=BLUE, lw=2.0), zorder=6)
    ax.text(x0 + 9.5 * cw, y_prev + 1.05, '花紋最像！\n選出 Vector = -10', ha='center', va='bottom',
            fontsize=9.2, fontweight='bold', color=BLUE,
            bbox=dict(boxstyle='round,pad=0.22', facecolor=BLUE_BG, edgecolor=BLUE, lw=1.3))

    # Copy arrows on current line: -10 -> P0(0), -9 -> P1(1), -8 -> P2(2)
    for k in range(3):
        src_x = x0 + (6 + k) * cw + cw / 2   # -10, -9, -8
        dst_x = x0 + (16 + k) * cw + cw / 2  # 0, 1, 2
        rad = 0.28 + k * 0.06
        ax.annotate('', xy=(dst_x, y_curr - 0.02), xytext=(src_x, y_curr - 0.02),
                    arrowprops=dict(arrowstyle='->', color=RED, lw=2.0, connectionstyle=f'arc3,rad={rad}'), zorder=6)

    ax.text(x0 + 12.5 * cw, 0.82, '直接抄目前這行左方 10 格的重建像素：\nP0 ← (-10)、P1 ← (-9)、P2 ← (-8)！',
            ha='center', va='center', fontsize=10.0, fontweight='bold', color='#991B1B',
            bbox=dict(boxstyle='round,pad=0.35', facecolor=RED_BG, edgecolor=RED, lw=1.5))

    ax.text(3.2, 0.72, '※ 向量只允許 -3 ～ -10（-1/-2 還在\n   同一組內沒算完；-1 只當裁判決定\n   是否改回 MMAP）。',
            ha='center', va='center', fontsize=8.8, color=SLATE,
            bbox=dict(boxstyle='round,pad=0.30', facecolor=AMBER_BG, edgecolor=AMBER, lw=1.2))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p03_01_bp_search_copy.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig P4-1: SSM Funnel Shifter "Who's Low Gets Next Mux Word" (Part 4 Sec 4.6)
# ==============================================================================
def make_p4_ssm():
    fig, ax = plt.subplots(figsize=(13.5, 6.5), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 6.8)
    ax.axis('off')

    ax.text(6.75, 6.45, '圖 4-1：無標籤 Mux Word 如何對號入座？「誰的水位低於 36 就先補貨！」',
            ha='center', va='center', fontsize=14.6, fontweight='bold', color=DARK)
    ax.text(6.75, 6.06, '依據原 PDF Sec 3.5.2（p.41–42）與 Sec 6.7.2–6.7.3（p.106）：8 bpc 下 maxSeSize=36、Mux Word=48 bit，同時缺貨固定依 Y → Co → Cg 順序補貨',
            ha='center', va='center', fontsize=9.6, color=SLATE)

    # Plot 4 steps as bar panels for Y, Co, Cg fullness BEFORE request (with red dashed line at 36)
    steps = [
        ('T0 開局', [0, 0, 0], ['補 Y (+48)', '補 Co (+48)', '補 Cg (+48)'], '三條皆 < 36 → 連發 Y, Co, Cg'),
        ('T1（耗 16/10/8）', [32, 38, 40], ['補 Y (+48)', '', ''], '僅 Y=32 < 36 → 發 1 包給 Y'),
        ('T2（耗 14/12/14）', [66, 26, 26], ['', '補 Co (+48)', '補 Cg (+48)'], 'Co/Cg 皆 26 < 36 → 依序發 Co, Cg'),
        ('T3（耗 35/10/10）', [31, 64, 64], ['補 Y (+48)', '', ''], '僅 Y=31 < 36 → 發 1 包給 Y'),
    ]

    bar_cols = ['#475569', BLUE, RED]
    bar_names = ['Y', 'Co', 'Cg']

    for si, (title, vals, reqs, note) in enumerate(steps):
        px = 0.45 + si * 3.22
        py = 2.05
        pw = 2.95
        ph = 3.55
        add_box(ax, px, py, pw, ph, '', 'white', '#CBD5E1', lw=1.4, radius=0.08, zorder=1)
        ax.text(px + pw / 2, py + ph - 0.25, title, ha='center', va='center', fontsize=10.5, fontweight='bold', color=DARK)

        # Chart area inside card: y from py+0.85 to py+2.95 represents 0..80 bits
        cy0 = py + 0.88
        ch = 2.05
        # Red threshold line at 36/80
        ty = cy0 + (36.0 / 80.0) * ch
        ax.plot([px + 0.18, px + pw - 0.18], [ty, ty], linestyle='--', color=RED, lw=1.6, zorder=4)
        ax.text(px + pw - 0.18, ty + 0.04, '門檻 36', ha='right', va='bottom', fontsize=8.0, fontweight='bold', color=RED, zorder=5)

        for bi in range(3):
            bx = px + 0.36 + bi * 0.82
            bh = max(0.04, (vals[bi] / 80.0) * ch)
            low = vals[bi] < 36
            ec = RED if low else bar_cols[bi]
            fc = '#FCA5A5' if low else '#DBEAFE' if bi == 1 else '#E2E8F0' if bi == 0 else '#FEE2E2'
            ax.add_patch(patches.Rectangle((bx, cy0), 0.56, bh, facecolor=fc, edgecolor=ec, lw=1.8, zorder=3))
            ax.text(bx + 0.28, cy0 + bh + 0.06, str(vals[bi]), ha='center', va='bottom',
                    fontsize=8.8, fontweight='bold', color=RED if low else DARK, zorder=5)
            ax.text(bx + 0.28, cy0 - 0.14, bar_names[bi], ha='center', va='top', fontsize=9.2, fontweight='bold', color=bar_cols[bi])
            if reqs[bi]:
                ax.text(bx + 0.28, cy0 - 0.42, '★要貨', ha='center', va='top', fontsize=8.0, fontweight='bold', color=RED)

        ax.text(px + pw / 2, py + 0.16, note, ha='center', va='center', fontsize=8.3, color=SLATE, fontweight='bold')

    # Bottom conveyor belt of Mux Words
    add_box(ax, 0.45, 0.35, 12.6, 1.32, '', '#F1F5F9', SLATE, lw=1.6, radius=0.08, zorder=1)
    ax.text(0.68, 1.38, '輸送帶上實際排隊的 Mux Word（每包 48 bit，完全不需標籤！）：',
            ha='left', va='center', fontsize=10.2, fontweight='bold', color=DARK)

    belt = [('Y', '#E2E8F0', '#475569'), ('Co', BLUE_BG, BLUE), ('Cg', RED_BG, RED),
            ('Y', '#E2E8F0', '#475569'), ('Co', BLUE_BG, BLUE), ('Cg', RED_BG, RED), ('Y', '#E2E8F0', '#475569')]
    for i, (lbl, fc, ec) in enumerate(belt):
        mx = 0.72 + i * 1.72
        add_box(ax, mx, 0.50, 1.48, 0.62, f'#{i+1} {lbl} (48b)', fc, ec, tc=DARK, fs=9.8, radius=0.05)
        if i < len(belt) - 1:
            ax.annotate('', xy=(mx + 1.69, 0.81), xytext=(mx + 1.50, 0.81),
                        arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p04_01_ssm_funnel.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig P4-2: Why Balance FIFO Needs 83 Groups (Part 4 Sec 4.7, cl_opus56 A7!)
# ==============================================================================
def make_p4_fifo83():
    fig, ax = plt.subplots(figsize=(13.2, 5.4), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 5.6)
    ax.axis('off')

    ax.text(6.6, 5.25, '圖 4-2：為什麼 Balance FIFO 要領先存「83 組」？（極端 1 bit/group 情境推導）',
            ha='center', va='center', fontsize=14.6, fontweight='bold', color=DARK)
    ax.text(6.6, 4.86, '依據原 PDF Sec 3.7.1（p.44）與 Sec 6.7.1（p.105）：8 bpc 下 Mux Word = 48 bit、maxSeSize = 36 bit → 領先量 = 48 + 36 - 1 = 83 組（249 pixel time）',
            ha='center', va='center', fontsize=9.6, color=SLATE)

    # Timeline x mapping: group 0..100 -> x in [1.7, 12.6]
    def gx(g):
        return 1.7 + (g / 100.0) * 10.9

    # Top timeline: Encoder producing Y bits (1 bit/group)
    y_enc = 3.55
    ax.text(0.25, y_enc + 0.25, '編碼端\n（Y 通道每組\n只產 1 bit）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=BLUE)
    ax.annotate('', xy=(12.85, y_enc), xytext=(1.65, y_enc), arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))
    add_box(ax, gx(0), y_enc + 0.12, gx(48) - gx(0) - 0.04, 0.56, '第 1 ～ 48 組\n湊滿第 1 包 (48 bit)', BLUE_BG, BLUE, fs=9.5, radius=0.05)
    add_box(ax, gx(48) + 0.04, y_enc + 0.12, gx(96) - gx(48) - 0.04, 0.56, '第 49 ～ 96 組\n湊滿第 2 包 (48 bit)', '#BFDBFE', BLUE, fs=9.5, radius=0.05)
    ax.plot([gx(96), gx(96)], [1.45, y_enc + 0.72], linestyle='--', color=BLUE, lw=1.8)
    ax.text(gx(96), y_enc + 0.78, 'Group 96\n第 2 包才湊滿！', ha='center', va='bottom', fontsize=9.2, fontweight='bold', color=BLUE)

    # Bottom timeline: Decoder consuming Y funnel shifter (1 bit/group, starts with 48 bits from Pack 1)
    y_dec = 1.65
    ax.text(0.25, y_dec + 0.25, '解碼端\n（模擬漏斗\n水位 < 36 要貨）', ha='left', va='center', fontsize=9.8, fontweight='bold', color=RED)
    ax.annotate('', xy=(12.85, y_dec), xytext=(1.65, y_dec), arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.6))
    add_box(ax, gx(0), y_dec + 0.12, gx(13) - gx(0), 0.56, '耗 13 組\n剩 35b', RED_BG, RED, fs=8.8, radius=0.05)
    ax.plot([gx(13), gx(13)], [y_dec - 0.05, 3.45], linestyle='--', color=RED, lw=1.8)
    ax.text(gx(13), y_dec - 0.12, 'Group 13\n水位 48-13=35 < 36\n立刻要求第 2 包！', ha='center', va='top', fontsize=9.0, fontweight='bold', color=RED)

    # Gap arrow: 96 - 13 = 83 groups!
    ax.annotate('', xy=(gx(96) - 0.05, 2.72), xytext=(gx(13) + 0.05, 2.72),
                arrowprops=dict(arrowstyle='<->', color=AMBER, lw=3.0))
    add_box(ax, (gx(13) + gx(96)) / 2 - 2.35, 2.40, 4.70, 0.65,
            '編碼端必須先領先跑 96 - 13 ＝ 83 組！\n（這段期間其他通道的資料都先寄放在 Balance FIFO）',
            AMBER_BG, AMBER, tc='#78350F', fs=9.6, radius=0.07, zorder=8)

    ax.text(6.6, 0.30, '公式對照：Balance FIFO 深度 = muxWordSize + maxSeSize - 1 = 48 + 36 - 1 = 83 個 Group（× 3 像素 = 249 pixel time）',
            ha='center', va='center', fontsize=9.8, fontweight='bold', color=DARK)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p04_02_balance_fifo_83.png'), dpi=200, facecolor=BG)
    plt.close(fig)


if __name__ == '__main__':
    make_p5_buckets()
    make_p5_scale()
    make_p3_bp()
    make_p4_ssm()
    make_p4_fifo83()
    print('All 5 Batch-2 figures generated successfully!')
