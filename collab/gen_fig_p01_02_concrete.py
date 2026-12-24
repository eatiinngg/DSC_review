# -*- coding: utf-8 -*-
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, Polygon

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
GRAY_Y = '#475569'
GRAY_BG = '#E2E8F0'


def rbox(ax, x, y, w, h, fc='white', ec='#94A3B8', lw=1.4, r=0.08, zorder=2, ls='-'):
    b = FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0.01,rounding_size={r}',
                       facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=zorder)
    ax.add_patch(b)
    return b


def make_concrete_unit_split():
    fig, ax = plt.subplots(figsize=(16.0, 9.6), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 16.0)
    ax.set_ylim(0, 9.8)
    ax.axis('off')

    # Main Title
    ax.text(8.0, 9.48, '圖 1-2：DSC 單位切分實體透視 —「畫面像素怎麼切」vs「位元流怎麼打包」',
            ha='center', va='center', fontsize=16, fontweight='bold', color=DARK)
    ax.text(8.0, 9.10, '具體實例：1920×1080 畫面、8 bpc RGB（YCoCg-R）、8 bpp、2 欄×10 列 Slice（每塊 960×108）｜依據原 PDF Fig 3-2, 3-3 (p.31–32), Sec 4.3 (p.67)',
            ha='center', va='center', fontsize=9.8, color=SLATE)

    # ==========================================================================
    # LEFT PANEL: SPATIAL PIXEL ZOOM (x: 0.25 .. 7.45)
    # ==========================================================================
    rbox(ax, 0.25, 0.35, 7.20, 8.45, fc='white', ec=BLUE, lw=2.0, r=0.14, zorder=1)
    ax.text(3.85, 8.52, 'A. 畫面空間切法（實體像素格逐層放大）',
            ha='center', va='center', fontsize=12.5, fontweight='bold', color=BLUE)

    # --- A1: Full 1920x1080 Screen (2 cols x 10 rows = 20 slices) ---
    ax.text(0.50, 8.12, '① 整張畫面 Picture (1920 × 1080)，切為 2 欄 × 10 列 = 20 塊 Slice',
            ha='left', va='center', fontsize=9.8, fontweight='bold', color=DARK)
    sx0, sy0, sw, sh = 0.65, 6.45, 3.10, 1.48
    for r in range(10):
        for c in range(2):
            cx = sx0 + c * (sw / 2)
            cy = sy0 + (9 - r) * (sh / 10)
            fc = '#93C5FD' if (r == 0 and c == 0) else '#F1F5F9'
            ec = BLUE if (r == 0 and c == 0) else '#94A3B8'
            lw = 2.0 if (r == 0 and c == 0) else 0.7
            ax.add_patch(patches.Rectangle((cx, cy), sw / 2, sh / 10, facecolor=fc, edgecolor=ec, lw=lw, zorder=3))
    ax.add_patch(patches.Rectangle((sx0, sy0), sw, sh, facecolor='none', edgecolor=DARK, lw=1.6, zorder=4))
    ax.text(sx0 + sw / 4, sy0 + sh - sh / 20, 'Slice(0,0)', ha='center', va='center', fontsize=7.6, fontweight='bold', color='#1E3A8A', zorder=5)
    ax.text(sx0 + sw / 2, sy0 - 0.14, '1920 像素（左 960 ＋ 右 960）', ha='center', va='top', fontsize=8.4, color=SLATE)

    # --- A2: Zoomed Slice (0,0) (960 x 108 lines) ---
    zx0, zy0, zw, zh = 4.30, 6.45, 2.85, 1.48
    # Zoom trapezoid from Slice(0,0) right edge (zorder=5 so it clearly originates from Slice(0,0)!)
    s00_rx = sx0 + sw / 2
    s00_top = sy0 + sh
    s00_bot = sy0 + sh - sh / 10
    poly1 = Polygon([(s00_rx, s00_top), (zx0, zy0 + zh), (zx0, zy0), (s00_rx, s00_bot)],
                    closed=True, facecolor='#93C5FD', edgecolor=BLUE, alpha=0.28, lw=1.3, zorder=5)
    ax.add_patch(poly1)
    ax.add_patch(patches.Rectangle((zx0, zy0), zw, zh, facecolor='#F8FAFC', edgecolor=BLUE, lw=2.0, zorder=6))
    # Draw horizontal scanlines inside Slice
    for li in range(1, 9):
        ly = zy0 + zh - li * (zh / 9)
        ax.plot([zx0, zx0 + zw], [ly, ly], color='#CBD5E1', lw=0.7, zorder=6)
    # Highlight Line 0 at top of Slice
    l0_h = zh / 5.5
    ax.add_patch(patches.Rectangle((zx0, zy0 + zh - l0_h), zw, l0_h, facecolor=CYAN_BG, edgecolor=CYAN, lw=1.8, zorder=7))
    ax.text(zx0 + zw / 2, zy0 + zh - l0_h / 2, 'Line 0（960 像素 = 320 個 Group）',
            ha='center', va='center', fontsize=8.2, fontweight='bold', color='#155E75', zorder=8)
    ax.text(zx0 + zw / 2, zy0 + 0.55, '② 單一 Slice (0,0)\n960 × 108 像素\n（共 108 條掃描線；Slice 之間彼此獨立）',
            ha='center', va='center', fontsize=8.3, color=SLATE, linespacing=1.35, zorder=8)

    # --- A3: Zoomed Line 0 -> Groups (3 pixels each) ---
    ax.text(0.50, 5.86, '③ 放大 Line 0：每連續 3 顆像素組成 1 個 Group（960 ÷ 3 = 320 組）',
            ha='left', va='center', fontsize=9.8, fontweight='bold', color=DARK,
            bbox=dict(boxstyle='square,pad=0.08', facecolor='white', edgecolor='none'), zorder=6)
    # Clean L-shaped elbow connector from Line 0 down to A3 (no text crossing)
    ax.plot([zx0 + zw * 0.5, zx0 + zw * 0.5, 3.85, 3.85], [zy0 + zh - l0_h, 6.18, 6.18, 5.56],
            color=CYAN, lw=1.4, ls='--', zorder=2)

    gx0, gy0, gh = 0.55, 4.78, 0.72
    # Group 0 (3 pixel cells) highlighted in amber/green
    pw = 0.58
    for gi, (gname, pstart, gfc, gec) in enumerate([
        ('Group 0', 0, GREEN_BG, GREEN),
        ('Group 1', 3, '#F1F5F9', '#64748B'),
        ('Group 2', 6, '#F1F5F9', '#64748B'),
    ]):
        bx = gx0 + gi * (3 * pw + 0.14)
        for pi in range(3):
            px = bx + pi * pw
            ax.add_patch(patches.Rectangle((px, gy0), pw, gh, facecolor=gfc, edgecolor=gec, lw=1.6 if gi == 0 else 1.0, zorder=3))
            ax.text(px + pw / 2, gy0 + gh / 2, f'P{pstart + pi}', ha='center', va='center',
                    fontsize=8.8, fontweight='bold', color=DARK, zorder=4)
        ax.text(bx + 1.5 * pw, gy0 - 0.12, gname, ha='center', va='top',
                fontsize=8.6, fontweight='bold' if gi == 0 else 'normal', color=GREEN if gi == 0 else SLATE)
    # Dots + Group 319
    ax.text(6.16, gy0 + gh / 2, '...', ha='center', va='center', fontsize=14, fontweight='bold', color=MUTED)
    ax.add_patch(patches.Rectangle((6.40, gy0), 0.78, gh, facecolor='#F1F5F9', edgecolor='#64748B', lw=1.0, zorder=3))
    ax.text(6.79, gy0 + gh / 2, 'P957..959', ha='center', va='center', fontsize=7.6, color=SLATE)
    ax.text(6.79, gy0 - 0.12, 'Grp 319', ha='center', va='top', fontsize=8.2, color=SLATE)

    # --- A4: Zoomed Group 0 -> 3 Concrete Pixels with real (Y, Co, Cg) Sample numbers ---
    ax.text(0.50, 4.05, '④ 放大 Group 0：3 顆實體像素與各自的 (Y, Co, Cg) 樣本數值',
            ha='left', va='center', fontsize=9.8, fontweight='bold', color=DARK,
            bbox=dict(boxstyle='square,pad=0.08', facecolor='white', edgecolor='none'), zorder=6)
    # Zoom trapezoid cleanly from Group 0 bottom to A4 top
    poly2 = Polygon([(gx0, gy0 - 0.34), (gx0 + 3 * pw, gy0 - 0.34), (6.85, 3.72), (0.65, 3.72)],
                    closed=True, facecolor=GREEN_BG, edgecolor=GREEN, alpha=0.30, lw=1.0, zorder=2)
    ax.add_patch(poly2)

    pixels = [
        ('像素 P0', 167, 207, 341),
        ('像素 P1', 170, 205, 339),
        ('像素 P2', 168, 208, 340),
    ]
    for pi, (pname, yv, cov, cgv) in enumerate(pixels):
        px = 0.65 + pi * 2.12
        rbox(ax, px, 1.85, 1.94, 1.85, fc='#F8FAFC', ec=GREEN, lw=1.8, r=0.08, zorder=3)
        ax.text(px + 0.97, 3.48, pname, ha='center', va='center', fontsize=10.0, fontweight='bold', color='#14532D', zorder=4)
        # 3 sample bars inside each pixel
        for si, (sname, sval, sfc, sec) in enumerate([
            ('Y  (8b)', yv, GRAY_BG, GRAY_Y),
            ('Co (9b)', cov, BLUE_BG, BLUE),
            ('Cg (9b)', cgv, RED_BG, RED),
        ]):
            sy = 2.95 - si * 0.48
            rbox(ax, px + 0.12, sy, 1.70, 0.38, fc=sfc, ec=sec, lw=1.2, r=0.05, zorder=4)
            ax.text(px + 0.22, sy + 0.19, sname, ha='left', va='center', fontsize=8.4, fontweight='bold', color=sec, zorder=5)
            ax.text(px + 1.72, sy + 0.19, f'= {sval}', ha='right', va='center', fontsize=9.0, fontweight='bold', color=DARK, zorder=5)

    # Bottom explanation in Left Panel
    rbox(ax, 0.55, 0.58, 6.60, 0.96, fc=BLUE_BG, ec=BLUE, lw=1.3, r=0.08, zorder=3)
    ax.text(3.85, 1.06,
            '進入壓縮引擎前，Group 0 的 9 個樣本會「按色彩分量拆成三路」：\n'
            '• Y 路：(167, 170, 168)    • Co 路：(207, 205, 208)    • Cg 路：(341, 339, 340)\n'
            '（註：Native 4:2:2 / 4:2:0 會把 6 顆實際像素裝成 3 顆半寬容器像素＝1 Group）',
            ha='center', va='center', fontsize=8.8, color='#1E3A8A', linespacing=1.42, zorder=4)

    # Center Arrow (Left -> Right)
    ax.annotate('', xy=(8.28, 4.90), xytext=(7.52, 4.90),
                arrowprops=dict(arrowstyle='->', color=AMBER, lw=4.0), zorder=8)
    ax.text(7.90, 5.20, '預測\n量化\n熵編碼', ha='center', va='bottom', fontsize=9.8, fontweight='bold', color='#B45309')

    # ==========================================================================
    # RIGHT PANEL: BITSTREAM CONCRETE PACKING (x: 8.35 .. 15.75)
    # ==========================================================================
    rbox(ax, 8.35, 0.35, 7.40, 8.45, fc='white', ec=PURPLE, lw=2.0, r=0.14, zorder=1)
    ax.text(12.05, 8.52, 'B. 位元流打包切法（實際 bit 條帶與 48-bit 實切交錯）',
            ha='center', va='center', fontsize=12.5, fontweight='bold', color=PURPLE)

    # --- B1: Concrete variable-length Units for Group 0 (100% spec-exact DSU-VLC!) ---
    ax.text(8.60, 8.12, '① 單元 Unit：Group 0 三個分量各自編成「變長位元條」（P-mode 舉例）',
            ha='left', va='center', fontsize=9.6, fontweight='bold', color=DARK)

    # Scale: 1 bit = 0.24 x-units inside B1
    ux0 = 9.55
    u_specs = [
        (7.52, 'Y Unit\n(18 bits)', GRAY_Y, GRAY_BG, [('Prefix\n3b', 3), ('r0 (5b)', 5), ('r1 (5b)', 5), ('r2 (5b)', 5)]),
        (6.92, 'Co Unit\n(10 bits)', BLUE, BLUE_BG, [('P\n1b', 1), ('r0\n3b', 3), ('r1\n3b', 3), ('r2\n3b', 3)]),
        (6.32, 'Cg Unit\n(8 bits)', RED, RED_BG, [('P\n2b', 2), ('r0\n2b', 2), ('r1\n2b', 2), ('r2\n2b', 2)]),
    ]
    for uy, ulabel, uec, ufc, segs in u_specs:
        ax.text(8.60, uy + 0.22, ulabel, ha='left', va='center', fontsize=8.6, fontweight='bold', color=uec)
        cur_x = ux0
        for si, (stxt, sbits) in enumerate(segs):
            sw_b = sbits * 0.255
            sfc = '#CBD5E1' if (si == 0 and uec == GRAY_Y) else ('#93C5FD' if si == 0 and uec == BLUE else ('#FCA5A5' if si == 0 and uec == RED else ufc))
            ax.add_patch(patches.Rectangle((cur_x, uy), sw_b, 0.44, facecolor=sfc, edgecolor=uec, lw=1.3, zorder=3))
            ax.text(cur_x + sw_b / 2, uy + 0.22, stxt, ha='center', va='center', fontsize=7.4, fontweight='bold', color=DARK, zorder=4)
            cur_x += sw_b
        ax.text(cur_x + 0.12, uy + 0.22, f'共 {sum(b for _, b in segs)} bits', ha='left', va='center', fontsize=8.3, color=SLATE, fontweight='bold')

    # --- B2: Substream Layer + Exact 48-bit Cut Marks ---
    ax.text(8.60, 5.82, '② 子串流 Substream Layer：各通道頭尾相接，滿 48 bits 就切一刀成 Mux Word',
            ha='left', va='center', fontsize=9.6, fontweight='bold', color=DARK)

    # Bit ruler: 0 .. 76 bits mapped to x in [9.45 .. 15.45] (6.0 units -> 0.07895 per bit)
    bx0 = 9.45
    bscale = 5.95 / 76.0
    cut48_x = bx0 + 48 * bscale

    # Vertical 48-bit scissor cut line across all 3 substreams
    ax.plot([cut48_x, cut48_x], [3.68, 5.56], color='#DC2626', lw=2.2, ls='--', zorder=7)
    ax.text(cut48_x, 5.58, '第 48 bit 切線 (1 個 Mux Word)', ha='center', va='bottom',
            fontsize=8.3, fontweight='bold', color='#DC2626',
            bbox=dict(boxstyle='round,pad=0.16', facecolor='#FEF2F2', edgecolor='#DC2626', lw=1.0), zorder=8)

    streams = [
        (5.02, 'Y 子串流', GRAY_Y, GRAY_BG, [('G0(18b)', 18, True), ('G1(22b)', 22, False), ('G2前\n8b', 8, False), ('G2後(12b)', 12, False), ('G3(16b)', 16, False)]),
        (4.46, 'Co 子串流', BLUE, BLUE_BG, [('G0(10b)', 10, True), ('G1(12b)', 12, False), ('G2(9b)', 9, False), ('G3(17b)', 17, False), ('G4(14b)', 14, False), ('G5', 14, False)]),
        (3.90, 'Cg 子串流', RED, RED_BG, [('G0(8b)', 8, True), ('G1(10b)', 10, False), ('G2(8b)', 8, False), ('G3(12b)', 12, False), ('G4(10b)', 10, False), ('G5(14b)', 14, False), ('G6', 14, False)]),
    ]
    for sy, slbl, sec, sfc, units in streams:
        ax.text(8.58, sy + 0.21, slbl, ha='left', va='center', fontsize=8.8, fontweight='bold', color=sec)
        cx = bx0
        for utxt, ubits, is_g0 in units:
            uw = ubits * bscale
            ufc = '#FDE047' if is_g0 else sfc
            uec = '#CA8A04' if is_g0 else sec
            ax.add_patch(patches.Rectangle((cx, sy), uw, 0.42, facecolor=ufc, edgecolor=uec, lw=1.8 if is_g0 else 1.1, zorder=4))
            ax.text(cx + uw / 2, sy + 0.21, utxt, ha='center', va='center', fontsize=7.0, fontweight='bold', color=DARK, zorder=5)
            cx += uw
    # Clean unified column labels below all 3 streams (ZERO clipping!)
    ax.text(bx0 + 24 * bscale, 3.68, '← 左側 48 bits ＝ 第 1 包 Mux Word（Y#1 / Co#1 / Cg#1）→',
            ha='center', va='top', fontsize=7.8, fontweight='bold', color=DARK)
    ax.text(bx0 + 62 * bscale, 3.68, '← 續裝第 2 包 →',
            ha='center', va='top', fontsize=7.8, fontweight='bold', color=MUTED)

    # --- B3: Slice Layer — Interleaved 48-bit Mux Words ---
    ax.text(8.60, 3.22, '③ 切片層 Slice Layer：把 48-bit Mux Word 依解碼端需求順序交錯排成一條流',
            ha='left', va='center', fontsize=9.6, fontweight='bold', color=DARK)

    mx0, my0, mw, mh = 8.60, 2.38, 1.10, 0.62
    mux_blocks = [
        ('Y#1 (48b)\n含 G0 的 Y', GRAY_BG, GRAY_Y, True),
        ('Co#1 (48b)\n含 G0 的 Co', BLUE_BG, BLUE, True),
        ('Cg#1 (48b)\n含 G0 的 Cg', RED_BG, RED, True),
        ('Y#2 (48b)\nG2 後半..', '#F1F5F9', '#64748B', False),
        ('Co#2 (48b)\nG4, G5..', '#EFF6FF', '#60A5FA', False),
        ('Cg#2 (48b)\nG5, G6..', '#FEF2F2', '#F87171', False),
    ]
    for mi, (mtxt, mfc, mec, has_g0) in enumerate(mux_blocks):
        x = mx0 + mi * (mw + 0.06)
        ax.add_patch(patches.Rectangle((x, my0), mw, mh, facecolor=mfc, edgecolor=mec, lw=1.8 if has_g0 else 1.1, zorder=3))
        if has_g0:
            # Small yellow badge strip on top showing Group 0 is split across these 3 blocks!
            ax.add_patch(patches.Rectangle((x + 0.04, my0 + mh - 0.13), 0.36, 0.10, facecolor='#FDE047', edgecolor='#CA8A04', lw=0.9, zorder=5))
        ax.text(x + mw / 2, my0 + mh / 2 - (0.04 if has_g0 else 0), mtxt, ha='center', va='center',
                fontsize=7.3, fontweight='bold', color=DARK, linespacing=1.25, zorder=4)

    # Highlight callout proving Group 0 is scattered!
    rbox(ax, 8.60, 1.72, 6.90, 0.48, fc='#FEF9C3', ec='#CA8A04', lw=1.4, r=0.06, zorder=4)
    ax.text(12.05, 1.96, '★ 黃色標記證明：Group 0 的 36 bits 被拆散在 Y#1、Co#1、Cg#1 三包裡，在位元流中絕非連續一段！',
            ha='center', va='center', fontsize=8.6, fontweight='bold', color='#854D0E', zorder=5)

    # --- B4: Picture Layer (Chunks + Separate 128B PPS) ---
    ax.text(8.60, 1.42, '④ 畫面層 Picture Layer：經 Rate Buffer 定速切成等長 Chunk（外加獨立 128B PPS）',
            ha='left', va='center', fontsize=9.6, fontweight='bold', color=DARK)

    # PPS box (outside the 3 layers)
    rbox(ax, 8.60, 0.56, 1.48, 0.66, fc=PURPLE_BG, ec=PURPLE, lw=1.8, r=0.06, ls='--', zorder=3)
    ax.text(9.34, 0.89, '128B PPS\n(獨立傳送)', ha='center', va='center', fontsize=8.2, fontweight='bold', color=PURPLE, zorder=4)
    ax.text(10.22, 0.89, '+', ha='center', va='center', fontsize=12, fontweight='bold', color=SLATE)

    chunk_items = [
        ('左 Slice\nChunk #1 (960B)', '#FEE2E2', RED),
        ('右 Slice\nChunk #1 (960B)', GREEN_BG, GREEN),
        ('左 Slice\nChunk #2 (960B)', '#FEE2E2', RED),
        ('右 Slice\nChunk #2 (960B)', GREEN_BG, GREEN),
    ]
    for ci, (ctxt, cfc, cec) in enumerate(chunk_items):
        cx = 10.42 + ci * 1.28
        rbox(ax, cx, 0.56, 1.20, 0.66, fc=cfc, ec=cec, lw=1.4, r=0.05, zorder=3)
        ax.text(cx + 0.60, 0.89, ctxt, ha='center', va='center', fontsize=7.6, fontweight='bold', color=DARK, zorder=4)

    plt.tight_layout()
    out = os.path.join(OUT_DIR, 'fig_p01_02_two_trees.png')
    fig.savefig(out, dpi=200, facecolor=BG)
    plt.close(fig)
    print('Saved concrete fig_p01_02_two_trees.png!')


if __name__ == '__main__':
    make_concrete_unit_split()
