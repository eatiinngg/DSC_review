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
BLUE = '#2563EB'
BLUE_BG = '#DBEAFE'
CYAN = '#0891B2'
CYAN_BG = '#CFFAFE'
GREEN = '#16A34A'
GREEN_BG = '#DCFCE7'
RED = '#DC2626'
RED_BG = '#FEE2E2'
AMBER = '#D97706'
AMBER_BG = '#FEF3C7'
PURPLE = '#7C3AED'
PURPLE_BG = '#EDE9FE'
PINK = '#DB2777'
PINK_BG = '#FCE7F3'


def rbox(ax, x, y, w, h, text='', fc='white', ec='#94A3B8', tc=DARK, fs=9.5, fw='bold', lw=1.6, r=0.07, zorder=3, ls='-'):
    b = FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0.01,rounding_size={r}',
                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder)
    ax.add_patch(b)
    if text:
        ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
                color=tc, fontsize=fs, fontweight=fw, linespacing=1.35, zorder=zorder + 1)
    return b


# ==============================================================================
# Fig 6-1 (Concrete Edition): Real 48-bit Funnel Bar, Real 2x4 Pixel Grid, Real 32-Slot ICH Swatch
# Verified math by cl_opus56:
#   Prev line: [157][c=158][b=159][d=160]; Curr line left neighbor a=158 -> MMAP P0=159
#   Y unit QE=[+1,0,-2] (2b each, predSize=2) -> 1 + 3*2 = 7 bits (48 -> 41)
#   R0 = +1 << 3 = +8 -> Reconstructed Y0 = 159 + 8 = 167
#   Total Group bits = Y 7 + Co 4 + Cg 5 = 16 bits
#   Inv CSC: (Y=167, Co=207, Cg=341) -> (R=101, G=210, B=150)
# ==============================================================================
def make_fig_p6_1():
    fig, ax = plt.subplots(figsize=(15.6, 8.8), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 15.6)
    ax.set_ylim(0, 9.0)
    ax.axis('off')

    ax.text(7.8, 8.66, '圖 6-1：解碼端實體數值流 —「藍色反著做」×「橘色同步重算」＋「綠色 ICH 旁路」',
            ha='center', va='center', fontsize=15.0, fontweight='bold', color=DARK)
    ax.text(7.8, 8.26, '實例：8 bpc RGB、P-mode（qLevelY=3，除數 8）｜依據原 PDF Fig 3-5 (p.34)、Sec 6.4.1 (p.83)、Sec 7.1–7.7 (p.126–132)',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    # Legend bar
    rbox(ax, 1.45, 7.68, 3.85, 0.36, '■ 藍色模組：跟編碼端「反著做」', BLUE_BG, BLUE, tc='#1E3A8A', fs=9.2, r=0.05)
    rbox(ax, 5.75, 7.68, 4.15, 0.36, '■ 橘色模組：跟編碼端「同方向再算一次」', AMBER_BG, AMBER, tc='#78350F', fs=9.2, r=0.05)
    rbox(ax, 10.35, 7.68, 3.80, 0.36, '■ 綠色旁路：ICH 直接查表，繞過反量化', GREEN_BG, GREEN, tc='#14532D', fs=9.2, r=0.05)

    # === TOP BLUE ROW (y = 5.15 .. 7.35) ===
    y_top = 5.15
    h_top = 2.15

    # Box 1: SSM Demux with concrete 48-bit bar (7b cut + 41b remaining)
    rbox(ax, 0.30, y_top, 2.55, h_top, '', BLUE_BG, BLUE, lw=1.8, r=0.08)
    ax.text(1.575, y_top + 1.88, '① 位元流解多工 (Y 漏斗)', ha='center', va='center', fontsize=9.4, fontweight='bold', color='#1E3A8A')
    ax.text(1.575, y_top + 1.54, '48-bit 漏斗移位器切片：', ha='center', va='center', fontsize=8.2, color=SLATE)
    # Concrete 48-bit bar: 7b (red-amber consumed) + 41b (blue remaining)
    bar_x, bar_y, bar_w = 0.48, y_top + 0.96, 2.20
    w7 = bar_w * (7.0 / 48.0)
    ax.add_patch(patches.Rectangle((bar_x, bar_y), w7, 0.38, facecolor='#FDE047', edgecolor='#CA8A04', lw=1.4, zorder=4))
    ax.add_patch(patches.Rectangle((bar_x + w7, bar_y), bar_w - w7, 0.38, facecolor='#93C5FD', edgecolor=BLUE, lw=1.4, zorder=4))
    ax.text(bar_x + w7 / 2, bar_y + 0.19, '7b', ha='center', va='center', fontsize=7.6, fontweight='bold', color=DARK, zorder=5)
    ax.text(bar_x + w7 + (bar_w - w7) / 2, bar_y + 0.19, '剩餘 41 bits', ha='center', va='center', fontsize=8.0, fontweight='bold', color='#1E3A8A', zorder=5)
    ax.text(1.575, y_top + 0.46, '本組 Y 切走 7 bits\n水位 48 → 41 (>=36 不補貨)', ha='center', va='center', fontsize=8.1, color=DARK, linespacing=1.35)

    # Box 2: Entropy Decode with concrete 7-bit unit layout [1b prefix | 2b | 2b | 2b]
    rbox(ax, 3.25, y_top, 2.55, h_top, '', BLUE_BG, BLUE, lw=1.8, r=0.08)
    ax.text(4.525, y_top + 1.88, '② 熵解碼 (DSU-VLC)', ha='center', va='center', fontsize=9.4, fontweight='bold', color='#1E3A8A')
    ax.text(4.525, y_top + 1.54, '拆解剛切出的 7 bits：', ha='center', va='center', fontsize=8.2, color=SLATE)
    ux = 3.45
    segs = [('P:1\n1b', 0.38, '#CBD5E1'), ('+1\n2b', 0.58, '#FEF9C3'), ('0\n2b', 0.58, '#FEF9C3'), ('-2\n2b', 0.58, '#FEF9C3')]
    for txt, sw, sfc in segs:
        ax.add_patch(patches.Rectangle((ux, y_top + 0.92), sw, 0.44, facecolor=sfc, edgecolor=BLUE, lw=1.2, zorder=4))
        ax.text(ux + sw / 2, y_top + 1.14, txt, ha='center', va='center', fontsize=7.4, fontweight='bold', color=DARK, zorder=5)
        ux += sw
    ax.text(4.525, y_top + 0.44, '預測尺寸=2 → 實需 2b\n解出量化殘差 QE=[+1, 0, -2]', ha='center', va='center', fontsize=8.0, color=DARK, linespacing=1.35)

    # Box 3: Inv Quant + Recon
    rbox(ax, 6.20, y_top, 2.55, h_top, '', BLUE_BG, BLUE, lw=1.8, r=0.08)
    ax.text(7.475, y_top + 1.88, '③ 反量化 ＋ 重建 (P-mode)', ha='center', va='center', fontsize=9.3, fontweight='bold', color='#1E3A8A')
    ax.text(7.475, y_top + 1.04,
            '左移 << 3 (乘回 8)：\n'
            'R = [+8, 0, -16]\n\n'
            '加上同步預測 P0 = 159：\n'
            '重建 Y0 = 159 + 8 = 167',
            ha='center', va='center', fontsize=8.4, fontweight='bold', color=DARK, linespacing=1.35)

    # Box 4: MUX
    rbox(ax, 9.20, y_top + 0.35, 1.65, 1.45,
         '模式選擇器\n(MUX)\n\nP-mode 走藍\nICH 走綠',
         PURPLE_BG, PURPLE, tc='#4C1D95', fs=9.0, lw=1.8, r=0.08)

    # Box 5: Inverse CSC with concrete RGB output
    rbox(ax, 11.30, y_top, 4.00, h_top, '', BLUE_BG, BLUE, lw=1.8, r=0.08)
    ax.text(13.30, y_top + 1.88, '④ 逆色彩轉換 ＋ Clamp (YCoCg-R → RGB)', ha='center', va='center', fontsize=9.2, fontweight='bold', color='#1E3A8A')
    # Concrete input -> output sample badges
    for i, (lbl, fc, ec) in enumerate([('Y=167', '#E2E8F0', '#475569'), ('Co=207', BLUE_BG, BLUE), ('Cg=341', RED_BG, RED)]):
        rbox(ax, 11.52 + i * 1.22, y_top + 1.24, 1.12, 0.38, lbl, fc, ec, fs=8.3, lw=1.2, r=0.05)
    ax.annotate('', xy=(13.30, y_top + 0.88), xytext=(13.30, y_top + 1.20), arrowprops=dict(arrowstyle='->', color=BLUE, lw=1.8))
    for i, (lbl, fc, ec) in enumerate([('R=101', '#FEE2E2', RED), ('G=210', GREEN_BG, GREEN), ('B=150', BLUE_BG, BLUE)]):
        rbox(ax, 11.52 + i * 1.22, y_top + 0.42, 1.12, 0.40, lbl, fc, ec, fs=8.5, lw=1.4, r=0.05)
    ax.text(13.30, y_top + 0.16, '夾限在 [0, 255] 後送往螢幕輸出', ha='center', va='center', fontsize=7.8, color=SLATE)

    # Blue row arrows
    for x1, x2 in [(2.85, 3.25), (5.80, 6.20), (8.75, 9.20), (10.85, 11.30)]:
        ax.annotate('', xy=(x2, y_top + 1.07), xytext=(x1, y_top + 1.07),
                    arrowprops=dict(arrowstyle='->', color=BLUE, lw=2.3), zorder=6)

    # === MIDDLE GREEN BYPASS: Concrete 32-Slot ICH Color Swatch Strip (x=8.20..12.80, y=2.82..4.42) ===
    y_ich = 2.82
    rbox(ax, 8.20, y_ich, 4.65, 1.56, '', GREEN_BG, GREEN, lw=1.8, r=0.08)
    ax.text(10.525, y_ich + 1.34, 'ICH 32 格調色盤（實體 25 歷史色票 ＋ 7 格上行鄰居）', ha='center', va='center', fontsize=8.8, fontweight='bold', color='#14532D')
    # Draw concrete miniature 32 color swatches!
    sw_colors = ['#FCA5A5', '#FDBA74', '#FDE047', '#86EFAC', '#93C5FD', '#C4B5FD', '#F9A8D4', '#CBD5E1']
    sx0 = 8.40
    sw_w = 0.132
    for si in range(32):
        sc = sw_colors[si % len(sw_colors)] if si < 25 else '#BAE6FD'
        sec = '#15803D' if si < 25 else '#0284C7'
        ax.add_patch(patches.Rectangle((sx0 + si * sw_w, y_ich + 0.84), sw_w - 0.015, 0.30,
                                       facecolor=sc, edgecolor=sec, lw=0.7, zorder=4))
    ax.text(sx0 + 12.5 * sw_w, y_ich + 0.72, 'I0 ～ I24（25 格歷史）', ha='center', va='top', fontsize=7.2, fontweight='bold', color='#15803D')
    ax.text(sx0 + 28.5 * sw_w, y_ich + 0.72, 'I25～I31(上行)', ha='center', va='top', fontsize=7.0, fontweight='bold', color='#0369A1')
    ax.text(10.525, y_ich + 0.28,
            '• 遇 Escape Code：依 3 個 5-bit 索引直接取色，繞過 ③ 反量化與 MMAP\n'
            '• 更新：P-mode 推入 3 新像素；ICH-mode 將命中格移至 MRU（每行末組不更新）',
            ha='center', va='center', fontsize=7.4, color='#14532D', linespacing=1.32)

    # VLD -> ICH green arrow (routed cleanly at y=4.68 then down into ICH left edge, ZERO overlap!)
    ax.annotate('', xy=(8.20, y_ich + 1.05), xytext=(4.85, y_top),
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=2.2, connectionstyle='angle,angleA=-90,angleB=180,rad=8'), zorder=6)
    ax.text(4.98, 4.65, 'ICH 索引 (Escape Code)', ha='left', va='center', fontsize=8.0, fontweight='bold', color=GREEN,
            bbox=dict(boxstyle='round,pad=0.14', facecolor='#F0FDF4', edgecolor=GREEN, lw=0.9), zorder=7)

    # ICH -> MUX straight up (x=10.02)
    ax.annotate('', xy=(10.02, y_top + 0.35), xytext=(10.02, y_ich + 1.56),
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=2.4), zorder=6)
    ax.text(10.14, 4.82, '直接輸出\n(不經反量化)', ha='left', va='center', fontsize=7.9, fontweight='bold', color=GREEN)

    # === BOTTOM ORANGE ROW (y = 0.35 .. 2.28) ===
    y_bot = 0.35
    h_bot = 1.92

    # Box 5: RC (total 16 bits = Y 7 + Co 4 + Cg 5)
    rbox(ax, 0.30, y_bot, 4.20, h_bot,
         '⑤ 碼率控制 RC（同方向同步重算）\n'
         '• 記帳整組消耗：Y 7 ＋ Co 4 ＋ Cg 5 ＝ 16 bits\n'
         '• 讀出位元流附帶的 Flatness 旗標\n'
         '• 同步算出後續 QP（短期→Grp+2、長期→Grp+3，\n'
         '  見 Fig 6-13），查表得 qLevelY = 3',
         AMBER_BG, AMBER, tc='#78350F', fs=8.3, r=0.08)

    # Box 6: Concrete 2x4 Pixel Neighborhood Grid for MMAP (a=158 from curr line, c/b/d from Line Buffer!)
    rbox(ax, 4.95, y_bot, 5.10, h_bot, '', AMBER_BG, AMBER, lw=1.8, r=0.08)
    ax.text(7.50, y_bot + 1.72, '⑥ 預測引擎 MMAP（實體鄰居格計算 P0 = 159）', ha='center', va='center', fontsize=9.0, fontweight='bold', color='#78350F')
    # Draw 2x4 pixel grid inside Box 6
    px0, py_prev, py_curr, pcw, pch = 5.18, y_bot + 1.04, y_bot + 0.56, 0.90, 0.44
    prev_cells = [('上左\n157', '#E0F2FE'), ('c=158\n(LB)', '#BAE6FD'), ('b=159\n(LB)', '#BAE6FD'), ('d=160\n(LB)', '#BAE6FD')]
    curr_cells = [('...', '#F8FAFC'), ('a=158\n(本行)', '#FED7AA'), ('P0=159\n→167', '#FCA5A5'), ('P1, P2\n平行算', '#FECACA')]
    for ci, (t, fc) in enumerate(prev_cells):
        ax.add_patch(patches.Rectangle((px0 + ci * pcw, py_prev), pcw, pch, facecolor=fc, edgecolor='#0284C7', lw=1.1, zorder=4))
        ax.text(px0 + ci * pcw + pcw / 2, py_prev + pch / 2, t, ha='center', va='center', fontsize=7.2, fontweight='bold', color=DARK, zorder=5)
    for ci, (t, fc) in enumerate(curr_cells):
        ax.add_patch(patches.Rectangle((px0 + ci * pcw, py_curr), pcw, pch, facecolor=fc, edgecolor='#C2410C', lw=1.1, zorder=4))
        ax.text(px0 + ci * pcw + pcw / 2, py_curr + pch / 2, t, ha='center', va='center', fontsize=7.2, fontweight='bold', color=DARK, zorder=5)
    ax.text(8.92, y_bot + 1.02, '上鄰 c,b,d\n來自 LB；\n左鄰 a 來自\n本行剛重建！', ha='left', va='center', fontsize=7.6, fontweight='bold', color='#9A3412', linespacing=1.28)
    ax.text(7.50, y_bot + 0.24, '依 Sec 6.4.1 (p.83)：a=158, c=158, b=159, d=160 → 預測 P0=159 → 加 R0(+8) 得 167',
            ha='center', va='center', fontsize=7.6, fontweight='bold', color='#78350F')

    # Box 7: Line Buffer
    rbox(ax, 10.50, y_bot, 4.80, h_bot,
         '⑦ 行緩衝 Line Buffer（儲存已重建上一行）\n'
         '• 存下 MUX 輸出的最終重建像素（P-mode 與 ICH 結果）\n'
         '• 若 cpntBitDepth > linebuf_depth，依規定同步四捨五入\n'
         '• 下一行供給 ⑥ MMAP（c/b/d）與綠色 ICH（I25..I31）\n'
         '  （註：Native 4:2:0 色度會參考再上一行）',
         AMBER_BG, AMBER, tc='#78350F', fs=8.2, r=0.08)

    # Arrows connecting bottom row (ZERO crossings!)
    # VLD -> RC (x=3.75 straight down to RC)
    ax.annotate('', xy=(2.40, y_bot + h_bot), xytext=(3.75, y_top),
                arrowprops=dict(arrowstyle='->', color=AMBER, lw=2.0, connectionstyle='angle,angleA=-90,angleB=0,rad=8'), zorder=5)
    ax.text(2.40, 3.65, '整組 16 bits\n+ Flatness', ha='center', va='center', fontsize=8.0, fontweight='bold', color='#B45309',
            bbox=dict(boxstyle='round,pad=0.18', facecolor='#FFFBEB', edgecolor=AMBER, lw=1.0), zorder=7)

    # RC -> InvQuant (x=6.45 straight up, well left of ICH at 8.20!)
    ax.annotate('', xy=(6.45, y_top), xytext=(3.95, y_bot + h_bot),
                arrowprops=dict(arrowstyle='->', color=AMBER, lw=1.9, ls='--', connectionstyle='angle,angleA=0,angleB=90,rad=10'), zorder=4)
    ax.text(5.30, 2.52, '送出 qLevelY=3', ha='center', va='center', fontsize=8.0, fontweight='bold', color='#B45309',
            bbox=dict(boxstyle='round,pad=0.14', facecolor='#FFFBEB', edgecolor=AMBER, lw=0.9), zorder=7)

    # Pred -> Recon (x=7.45 straight up, well left of ICH at 8.20!)
    ax.annotate('', xy=(7.45, y_top), xytext=(7.45, y_bot + h_bot),
                arrowprops=dict(arrowstyle='->', color=AMBER, lw=2.2), zorder=4)
    ax.text(7.45, 3.45, 'P0=159', ha='center', va='center', fontsize=8.2, fontweight='bold', color='#B45309',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='#FFFBEB', edgecolor=AMBER, lw=1.0), zorder=7)

    # MUX -> Line Buffer (routed cleanly at y=4.85 BELOW box ④, then down at x=13.75!)
    ax.plot([10.55, 10.55, 13.75], [y_top + 0.35, 4.85, 4.85], color=PURPLE, lw=2.0, zorder=5)
    ax.annotate('', xy=(13.75, y_bot + h_bot), xytext=(13.75, 4.85),
                arrowprops=dict(arrowstyle='->', color=PURPLE, lw=2.0), zorder=5)
    ax.text(13.85, 3.62, '最終重建像素\n寫回 Line Buffer\n並同步更新 ICH', ha='center', va='center', fontsize=8.1, fontweight='bold', color=PURPLE,
            bbox=dict(boxstyle='round,pad=0.22', facecolor=PURPLE_BG, edgecolor=PURPLE, lw=1.0), zorder=7)

    # Line Buffer -> Pred & ICH
    ax.annotate('', xy=(10.05, y_bot + 0.96), xytext=(10.50, y_bot + 0.96),
                arrowprops=dict(arrowstyle='->', color=AMBER, lw=2.2), zorder=6)
    ax.annotate('', xy=(11.75, y_ich), xytext=(11.75, y_bot + h_bot),
                arrowprops=dict(arrowstyle='->', color=GREEN, lw=1.9, ls='--'), zorder=5)
    ax.text(11.88, 2.54, '上一行 7 格', ha='left', va='center', fontsize=7.8, fontweight='bold', color=GREEN)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p06_01_decode_mirror_sync.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig 7-1: Concrete 128-Byte PPS Memory Map (clean, zero emoji warnings)
# ==============================================================================
def make_fig_p7_1():
    fig, ax = plt.subplots(figsize=(15.5, 9.6), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 15.5)
    ax.set_ylim(0, 9.8)
    ax.axis('off')

    ax.text(7.75, 9.48, '圖 7-1：128-Byte PPS 實體記憶體地圖（PPS0～127）與 PPS4 / PPS5 位元實戰拆解',
            ha='center', va='center', fontsize=15.2, fontweight='bold', color=DARK)
    ax.text(7.75, 9.10, '依據原 PDF Table 4-1 ～ Table 4-3（p.55–63）：把 128 個 Byte 依 8 大功能著色，並以共用算例實拆 PPS4 = 0x30、PPS5 = 0x80',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    GROUPS = {
        'fmt':  ('#DBEAFE', BLUE,   '① 版本與色彩格式 (PPS0–4)'),
        'size': ('#DCFCE7', GREEN,  '② 畫面與切片尺寸 (PPS6–13)'),
        'rate': ('#FEF3C7', AMBER,  '③ 碼率、Chunk與延遲 (PPS4–5, 14–19)'),
        'xform':('#EDE9FE', PURPLE, '④ RC 線性轉換參數 (PPS20–35)'),
        'flat': ('#FCE7F3', PINK,   '⑤ Flatness 範圍 (PPS36–37)'),
        'rcset':('#FEE2E2', RED,    '⑥ rc_parameter_set 50B (PPS38–87)'),
        'n42x': ('#CFFAFE', CYAN,   '⑦ Native 4:2:x 專用 (PPS88–93)'),
        'rsv':  ('#E2E8F0', '#64748B', '⑧ RESERVED 全填 0x00 (PPS94–127)'),
    }

    def byte_info(b):
        if b in (0, 1, 2, 3): return ('fmt', ['ver', 'id', 'rsv', 'bpc/lb'][b])
        if b == 4: return ('rate', 'flg+bpp')
        if b == 5: return ('rate', 'bpp[7:0]')
        if b in (6, 7): return ('size', 'pic_H')
        if b in (8, 9): return ('size', 'pic_W')
        if b in (10, 11): return ('size', 'slc_H')
        if b in (12, 13): return ('size', 'slc_W')
        if b in (14, 15): return ('rate', 'chk_sz')
        if b in (16, 17): return ('rate', 'xmit_d')
        if b in (18, 19): return ('rate', 'dec_d')
        if b in (20, 21): return ('xform', 'ini_sc')
        if b in (22, 23): return ('xform', 'sc_inc')
        if b in (24, 25): return ('xform', 'sc_dec')
        if b in (26, 27): return ('xform', '1st_ln')
        if b in (28, 29): return ('xform', 'nfl_of')
        if b in (30, 31): return ('xform', 'slc_of')
        if b in (32, 33): return ('xform', 'ini_of')
        if b in (34, 35): return ('xform', 'fin_of')
        if b == 36: return ('flat', 'fl_min')
        if b == 37: return ('flat', 'fl_max')
        if b in (38, 39): return ('rcset', 'mod_sz')
        if b == 40: return ('rcset', 'edge_f')
        if b == 41: return ('rcset', 'q_lim0')
        if b == 42: return ('rcset', 'q_lim1')
        if b == 43: return ('rcset', 'tgt_hl')
        if 44 <= b <= 57: return ('rcset', f'thr[{b-44}]')
        if 58 <= b <= 87: return ('rcset', f'rng[{(b-58)//2}]')
        if b == 88: return ('n42x', 'n420/22')
        if b == 89: return ('n42x', '2nd_ln')
        if b in (90, 91): return ('n42x', 'nsl_of')
        if b in (92, 93): return ('n42x', '2nd_aj')
        return ('rsv', '0x00')

    gx0, gy0 = 0.80, 4.45
    cw, ch = 0.89, 0.50
    for c in range(16):
        ax.text(gx0 + c * cw + cw / 2, gy0 + 8 * ch + 0.14, f'+{c:X}', ha='center', va='bottom', fontsize=8.2, fontweight='bold', color=MUTED)
    for r in range(8):
        ry = gy0 + (7 - r) * ch
        ax.text(gx0 - 0.12, ry + ch / 2, f'PPS{r*16:3d}', ha='right', va='center', fontsize=8.0, fontweight='bold', color=MUTED)
        for c in range(16):
            b = r * 16 + c
            gkey, short_lbl = byte_info(b)
            fc, ec, _ = GROUPS[gkey]
            cx = gx0 + c * cw
            ax.add_patch(patches.Rectangle((cx, ry), cw, ch, facecolor=fc, edgecolor=ec, lw=1.0, zorder=3))
            ax.text(cx + cw / 2, ry + ch * 0.68, f'{b}', ha='center', va='center', fontsize=7.0, fontweight='bold', color=SLATE, zorder=4)
            ax.text(cx + cw / 2, ry + ch * 0.28, short_lbl, ha='center', va='center', fontsize=6.5, color=DARK, zorder=4)

    for hb in (4, 5):
        hx = gx0 + hb * cw
        hy = gy0 + 7 * ch
        ax.add_patch(patches.Rectangle((hx, hy), cw, ch, facecolor='none', edgecolor='#B91C1C', lw=2.5, zorder=6))

    keys = list(GROUPS.keys())
    for i, k in enumerate(keys):
        fc, ec, lbl = GROUPS[k]
        lx = 0.45 + (i % 4) * 3.72
        ly = 4.04 if i < 4 else 3.68
        ax.add_patch(patches.Rectangle((lx, ly), 0.24, 0.22, facecolor=fc, edgecolor=ec, lw=1.3, zorder=3))
        ax.text(lx + 0.32, ly + 0.11, lbl, ha='left', va='center', fontsize=8.4, fontweight='bold', color=DARK)

    rbox(ax, 0.35, 0.30, 9.65, 3.15, '', 'white', '#B91C1C', lw=1.8, r=0.10, zorder=1)
    ax.text(5.18, 3.20, '【放大實戰拆解】PPS4 與 PPS5（共用算例：1920×1080、8 bpc RGB、8.0 bpp、CBR、BP 開啟）',
            ha='center', va='center', fontsize=10.4, fontweight='bold', color='#991B1B')

    ax.text(0.60, 2.66, 'PPS4\n= 0x30', ha='left', va='center', fontsize=9.8, fontweight='bold', color=DARK)
    pps4_bits = [
        ('7', '0', 'RSV', '#E2E8F0', '#64748B'),
        ('6', '0', 'RSV', '#E2E8F0', '#64748B'),
        ('5', '1', 'BP\n開啟', GREEN_BG, GREEN),
        ('4', '1', 'RGB\n轉YCoCg', BLUE_BG, BLUE),
        ('3', '0', 'Simple\n422', '#F1F5F9', '#64748B'),
        ('2', '0', 'VBR\n(CBR=0)', '#F1F5F9', '#64748B'),
        ('1', '0', 'bpp[9]', AMBER_BG, AMBER),
        ('0', '0', 'bpp[8]', AMBER_BG, AMBER),
    ]
    bx0 = 1.55
    bw = 1.00
    for idx, (bnum, bval, desc, fc, ec) in enumerate(pps4_bits):
        x = bx0 + idx * bw
        ax.add_patch(patches.Rectangle((x, 2.28), bw, 0.70, facecolor=fc, edgecolor=ec, lw=1.5, zorder=3))
        ax.text(x + bw / 2, 2.86, f'bit {bnum}', ha='center', va='center', fontsize=7.0, color=MUTED, zorder=4)
        ax.text(x + bw / 2, 2.63, bval, ha='center', va='center', fontsize=12.0, fontweight='bold', color=DARK, zorder=4)
        ax.text(x + bw / 2, 2.40, desc, ha='center', va='center', fontsize=6.6, color=SLATE, linespacing=1.05, zorder=4)

    ax.text(0.60, 1.48, 'PPS5\n= 0x80', ha='left', va='center', fontsize=9.8, fontweight='bold', color=DARK)
    for idx, bval in enumerate(['1', '0', '0', '0', '0', '0', '0', '0']):
        x = bx0 + idx * bw
        is_frac = idx >= 4
        fc = '#FEF9C3' if is_frac else AMBER_BG
        ax.add_patch(patches.Rectangle((x, 1.12), bw, 0.68, facecolor=fc, edgecolor=AMBER, lw=1.5, zorder=3))
        ax.text(x + bw / 2, 1.68, f'bpp[{7-idx}]', ha='center', va='center', fontsize=7.0, color=MUTED, zorder=4)
        ax.text(x + bw / 2, 1.42, bval, ha='center', va='center', fontsize=12.0, fontweight='bold', color=DARK, zorder=4)
        ax.text(x + bw / 2, 1.21, '小數位' if is_frac else '整數位', ha='center', va='center', fontsize=6.8, color='#92400E', zorder=4)

    ax.text(5.55, 0.68, '拼接 10-bit bits_per_pixel = {PPS4[1:0], PPS5[7:0]} = 00_1000_0000b = 0x080 = 128  →  128 ÷ 16 (4 小數位) ＝ 8.0 bpp！',
            ha='center', va='center', fontsize=9.1, fontweight='bold', color='#78350F',
            bbox=dict(boxstyle='round,pad=0.25', facecolor=AMBER_BG, edgecolor=AMBER, lw=1.2))

    rbox(ax, 10.25, 0.30, 4.90, 3.15, '', 'white', CYAN, lw=1.8, r=0.10, zorder=1)
    ax.text(12.70, 3.18, '【對照範例】Native 4:2:2 目標 8 bpp 怎麼填？',
            ha='center', va='center', fontsize=10.2, fontweight='bold', color='#155E75')
    ax.text(10.50, 1.72,
            '• 目標實際碼率仍是 8.0 bpp，但容器 1 像素＝2 實際像素：\n'
            '• PPS4–5 須填兩倍：16.0 × 16 ＝ 256 ＝ 0x100\n'
            '  → PPS4[1:0] = 01b，PPS5[7:0] = 0x00\n'
            '  → PPS88[0] (native_422) = 1\n\n'
            '• Chunk 大小計算（寬度自動減半為 1920>>1 = 960）：\n'
            '  chunk_size = ceil(16.0 × 960 ÷ 8) = 1920 bytes\n'
            '  （與 4:4:4 的 8.0 × 1920 ÷ 8 = 1920 bytes 完全抵銷！）',
            ha='left', va='center', fontsize=8.8, color=DARK, linespacing=1.42)

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p07_01_pps_128byte_layout.png'), dpi=200, facecolor=BG)
    plt.close(fig)


# ==============================================================================
# Fig 7-2: Concrete .dsc File Big-Endian Hex Packet Layout (with explicit '...' offset gaps!)
# ==============================================================================
def make_fig_p7_2():
    fig, ax = plt.subplots(figsize=(15.4, 6.9), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 15.4)
    ax.set_ylim(0, 7.1)
    ax.axis('off')

    ax.text(7.7, 6.75, '圖 7-2：打開 .dsc 測試檔長什麼樣？Big-Endian Hex 實體封包對照（CBR vs VBR）',
            ha='center', va='center', fontsize=14.8, fontweight='bold', color=DARK)
    ax.text(7.7, 6.36, '共用算例：1920×1080、8 bpc RGB、8.0 bpp、1 Slice/Line（chunk_size = 1920 bytes = 0x0780）｜依據原 PDF Annex A Table A-1 (p.134)',
            ha='center', va='center', fontsize=9.6, color=SLATE)

    # Top Card: CBR .dsc file (explicit gap '...' for 0x0005-06 and 0x000E-11!)
    rbox(ax, 0.28, 3.35, 14.84, 2.70, '', 'white', BLUE, lw=1.8, r=0.10, zorder=1)
    ax.text(0.52, 5.78, '① CBR 模式 .dsc 檔（vbr_enable = 0）：每個 Chunk 緊密相連、無額外長度欄（總長 = 4 + 128 + 1080×1920 = 2,073,732 bytes）',
            ha='left', va='center', fontsize=9.9, fontweight='bold', color=BLUE)

    cbr_blocks = [
        (0.48, 1.45, '0x0000–03', '44 53 43 46\n"DSCF" 魔術字', PURPLE_BG, PURPLE),
        (2.00, 0.96, '0x0004\n(PPS0)', '0x12\nv1.2', BLUE_BG, BLUE),
        (3.02, 0.56, '05–06', '...\n(id/rsv)', '#F1F5F9', '#94A3B8'),
        (3.64, 1.06, '0x0007\n(PPS3)', '0x89\n8bpc+9b', BLUE_BG, BLUE),
        (4.77, 1.42, '0x0008–09\n(PPS4–5)', '30 80\nRGB+BP+8bpp', AMBER_BG, AMBER),
        (6.26, 1.46, '0x000A–0D\n(PPS6–9)', '04 38 07 80\n1080×1920', GREEN_BG, GREEN),
        (7.78, 0.72, '0E–11\n(10–13)', '...\nslc_H/W', '#F1F5F9', '#94A3B8'),
        (8.56, 1.32, '0x0012–13\n(PPS14–15)', '07 80\nchk=1920B', AMBER_BG, AMBER),
        (9.94, 0.76, '14–83', '...\nPPS 餘下', '#F1F5F9', '#94A3B8'),
        (10.80, 1.98, '0x0084 起 (1920B)', 'Chunk 0\n(固定 1920 B)', '#FEE2E2', RED),
        (12.86, 2.04, '接續 (1920B)', 'Chunk 1 ... 1079\n(每包固定 1920 B)', '#FEE2E2', RED),
    ]
    for bx, bw, off, txt, fc, ec in cbr_blocks:
        ax.text(bx + bw / 2, 5.20, off, ha='center', va='bottom', fontsize=6.8, fontweight='bold', color=MUTED, linespacing=1.1)
        rbox(ax, bx, 4.16, bw, 0.98, txt, fc, ec, fs=7.6, r=0.05)

    ax.plot([2.02, 10.68], [3.93, 3.93], color=BLUE, lw=1.6)
    ax.text(6.35, 3.84, '← 128-Byte PPS 說明書（檔案偏移 0x0004 ～ 0x0083）→', ha='center', va='top', fontsize=8.6, fontweight='bold', color=BLUE)
    ax.plot([10.82, 14.88], [3.93, 3.93], color=RED, lw=1.6)
    ax.text(12.85, 3.84, '← 1080 個固定等長 Chunk →', ha='center', va='top', fontsize=8.6, fontweight='bold', color=RED)

    # Bottom Card: VBR .dsc file
    rbox(ax, 0.28, 0.35, 14.84, 2.70, '', 'white', GREEN, lw=1.8, r=0.10, zorder=1)
    ax.text(0.52, 2.78, '② VBR 模式 .dsc 檔（vbr_enable = 1）：每個 Chunk 前多 2-byte Big-Endian 長度欄（bytes_in_chunk），長度可變且可為 0！',
            ha='left', va='center', fontsize=9.9, fontweight='bold', color=GREEN)

    vbr_blocks = [
        (0.48, 1.45, '0x0000–03', '44 53 43 46\n"DSCF"', PURPLE_BG, PURPLE),
        (2.02, 2.40, '0x0004–0083 (128B)', 'PPS 說明書\n(0x0008 變 0x34：vbr=1)', BLUE_BG, BLUE),
        (4.56, 1.28, '0x0084–85 (2B)', '05 20\n長度=1312B', '#FDE047', '#CA8A04'),
        (5.90, 1.98, 'Chunk 0', '實際壓縮資料\n(1312 bytes)', GREEN_BG, GREEN),
        (8.00, 1.28, '下 2 Bytes', '00 00\n長度=0 B！', '#FDE047', '#CA8A04'),
        (9.34, 1.40, 'Chunk 1 (空)', '(0 bytes\n直接跳過！)', '#F1F5F9', '#64748B'),
        (10.86, 1.28, '下 2 Bytes', '06 40\n長度=1600B', '#FDE047', '#CA8A04'),
        (12.20, 2.68, 'Chunk 2 ...', '實際壓縮資料 (1600 B)\n... 直到最後一包', GREEN_BG, GREEN),
    ]
    for bx, bw, off, txt, fc, ec in vbr_blocks:
        ax.text(bx + bw / 2, 2.26, off, ha='center', va='bottom', fontsize=7.2, fontweight='bold', color=MUTED)
        rbox(ax, bx, 1.18, bw, 1.02, txt, fc, ec, fs=8.0, r=0.05)

    ax.text(7.7, 0.72, '※ 單檔限制提醒：每個 .dsc 檔案僅存放「單一張畫面（1 Picture）」；黃色 2-byte bytes_in_chunk 只在 VBR 模式下存在（Table A-1, p.134）。',
            ha='center', va='center', fontsize=9.0, fontweight='bold', color='#14532D',
            bbox=dict(boxstyle='round,pad=0.25', facecolor=GREEN_BG, edgecolor=GREEN, lw=1.1))

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'fig_p07_02_dsc_file_packet.png'), dpi=200, facecolor=BG)
    plt.close(fig)


if __name__ == '__main__':
    make_fig_p6_1()
    make_fig_p7_1()
    make_fig_p7_2()
    print('All 3 Batch-3 concrete figures finalized cleanly!')
