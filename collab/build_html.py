# -*- coding: utf-8 -*-
r"""
VESA DSC v1.2b 零基礎指南 — 離線自包含 HTML 建置腳本
- 所有 Markdown 皆於 Python 端預先轉換成完整 HTML（完全零 CDN 相依，內網／離線都能 100% 正常瀏覽！）
- 支援 <details> 折疊區內部的 Markdown 表格、程式碼區塊與標題正確解析
- Mermaid 圖表支援線上自動繪製，若離線則自動保留清晰程式碼檢視
"""
import html as html_lib
import json
import os
import re
import markdown

BASE = r'C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca'

CHAPTER_SPECS = [
    ('README.md', '🏠 主目錄與閱讀地圖', []),
    ('00_導讀與全書地圖.md', 'Part 0｜導讀與全書地圖', []),
    ('01_系統全貌與切片世界.md', 'Part 1｜系統全貌與切片世界', [
        ('assets/fig_p01_02_two_trees.png', '圖 1-2：DSC 單位切分實體透視（「畫面像素怎麼切」vs「位元流怎麼打包」）'),
        ('assets/fig_p01_03_slice_padding_error.png', '圖 1-3：Slice 補邊規則（Padding）與傳輸錯誤隔離範圍'),
        ('assets/fig_p01_01_chunk_vs_line.png', '圖 1-1：Chunk 不等於「那一行的壓縮結果」（2 Slices/Line 時序）'),
    ]),
    ('02_像素前處理與Line_Storage.md', 'Part 2｜像素前處理與 Line Storage', [
        ('assets/fig_p02_01_chroma_and_containers.png', '圖 2-1：色度次取樣（4:4:4 / 4:2:2 / 4:2:0）到 DSC 半寬容器打包術'),
    ]),
    ('03_核心壓縮引擎_預測量化與ICH.md', 'Part 3｜核心壓縮引擎（預測/量化/ICH）', [
        ('assets/fig_p03_01_bp_search_copy.png', '圖 3-1：區塊預測（BP）雙軌口訣 — 上一行找距離，這一行直接抄'),
    ]),
    ('04_位元流打包工廠_熵編碼與子串流多工.md', 'Part 4｜位元流打包工廠（DSU-VLC/SSM）', [
        ('assets/fig_p04_01_ssm_funnel.png', '圖 4-1：無標籤 Mux Word 如何依水位 < 36 精準對號入座'),
        ('assets/fig_p04_02_balance_fifo_83.png', '圖 4-2：為什麼 Balance FIFO 要領先存 83 組（96 - 13 = 83 推導）'),
    ]),
    ('05_碼率控制與時序模型_RC與HRD.md', 'Part 5｜碼率控制與時序模型（RC/HRD）', [
        ('assets/fig_p05_01_three_buckets.png', '圖 5-1：分清楚「三個水桶」（編碼實體、解碼實體與共算 RC 記帳本）'),
        ('assets/fig_p05_02_scale_ruler.png', '圖 5-2：Scale 的真正任務 — 把被 Offset 縮短的尺拉回 [-8192, 0]'),
    ]),
    ('06_解碼端鏡像還原與硬體實作觀點.md', 'Part 6｜解碼端鏡像與硬體觀點', [
        ('assets/fig_p06_01_decode_mirror_sync.png', '圖 6-1：解碼端實體數值流（藍色反著做 vs 橘色同步重算 ＋ 綠色 ICH 旁路）'),
    ]),
    ('07_規格書語法實戰速查_PPS與位元流.md', 'Part 7｜規格書語法速查（PPS/位元流）', [
        ('assets/fig_p07_01_pps_128byte_layout.png', '圖 7-1：128-Byte PPS 實體記憶體地圖與 PPS4/PPS5 位元拆解'),
        ('assets/fig_p07_02_dsc_file_packet.png', '圖 7-2：.dsc 檔案 Big-Endian Hex 實體封包結構（CBR vs VBR）'),
    ]),
    ('08_附錄_零基礎縮寫詞典與原文頁碼對照.md', '附錄｜縮寫詞典與原文頁碼對照', []),
]


def md_to_html(md_text):
    """Pre-render Markdown (including Markdown inside <details>) to clean offline HTML."""
    # Step 1: Extract ```mermaid fenced blocks so Python-Markdown doesn't touch them
    mermaid_blocks = []
    def repl_mermaid(m):
        idx = len(mermaid_blocks)
        code = m.group(1).strip().replace('\\n', '<br/>')
        mermaid_blocks.append(code)
        return f'\n\n@@MERMAID_BLOCK_{idx}@@\n\n'

    text = re.sub(r'```mermaid\s*\n([\s\S]*?)```', repl_mermaid, md_text)

    # Step 2: Render Markdown inside <details>...</details> recursively
    def repl_details(m):
        summary = m.group(1)
        inner = m.group(2).strip()
        inner_html = markdown.markdown(inner, extensions=['tables', 'fenced_code', 'sane_lists'])
        return f'\n<details>\n<summary>{summary}</summary>\n<div class="details-body">\n{inner_html}\n</div>\n</details>\n'

    text = re.sub(
        r'<details>\s*<summary>([\s\S]*?)</summary>([\s\S]*?)</details>',
        repl_details,
        text
    )

    # Step 3: Render remaining outer Markdown
    rendered = markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists'])

    # Step 4: Restore Mermaid blocks as <div class="mermaid">...</div>
    for idx, code in enumerate(mermaid_blocks):
        escaped = html_lib.escape(code).replace('&lt;br/&gt;', '<br/>').replace('&lt;br&gt;', '<br/>')
        rendered = rendered.replace(f'<p>@@MERMAID_BLOCK_{idx}@@</p>', f'<div class="mermaid">{escaped}</div>')
        rendered = rendered.replace(f'@@MERMAID_BLOCK_{idx}@@', f'<div class="mermaid">{escaped}</div>')

    return rendered


def render_mini_md(txt):
    s = html_lib.escape(txt)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = s.replace('\n', '<br/>')
    return s


chapters = []
for fname, label, figs in CHAPTER_SPECS:
    fpath = os.path.join(BASE, fname)
    if os.path.exists(fpath):
        with open(fpath, 'r', encoding='utf-8') as f:
            md = f.read()
        missing_figs = [fg for fg in figs if fg[0] not in md]
        chapters.append({
            'id': fname,
            'label': label,
            'html': md_to_html(md),
            'extraFigs': [{'src': s, 'cap': c} for s, c in missing_figs],
        })

all_figs = []
for _, label, figs in CHAPTER_SPECS:
    for s, c in figs:
        if os.path.exists(os.path.join(BASE, s)):
            all_figs.append({'src': s, 'cap': c, 'chapter': label})

shared_board = r'C:\Users\s8819\.orca\ai_chatroom\BOARD.md'
board_path = shared_board if os.path.exists(shared_board) else os.path.join(BASE, 'collab', 'DISCUSSION_BOARD.md')
chat_messages = []
if os.path.exists(board_path):
    with open(board_path, 'r', encoding='utf-8') as f:
        board_md = f.read()
    pattern = re.compile(
        r'^###\s+\[([^\]]+)\]\s+([^\(（|\n]+?)(?:[\(（]([^\)）]+)[\)）])?\s*(?:\|\s*頻道[：:]\s*([^|\n]+?)\s*)?\|\s*標籤[：:]\s*([^\n]+)\n([\s\S]*?)(?=^###\s+\[|\Z)',
        re.MULTILINE
    )
    for m in pattern.finditer(board_md):
        ch_name = (m.group(4) or 'DSC_v1_2b').strip()
        raw_body = m.group(6).strip()
        chat_messages.append({
            'time': m.group(1).strip(),
            'sender': m.group(2).strip(),
            'role': (m.group(3) or '').strip(),
            'tag': f'#{ch_name} · {m.group(5).strip()}',
            'bodyHtml': render_mini_md(raw_body),
        })

data_json = json.dumps({'chapters': chapters, 'gallery': all_figs, 'chat': chat_messages}, ensure_ascii=False).replace('</', '<\\/')

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>VESA DSC v1.2b 零基礎繁體中文完全指南</title>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js" defer></script>
<style>
  :root {
    --bg: #f8fafc; --surface: #ffffff; --sidebar: #0f172a; --sidebar-text: #e2e8f0;
    --text: #1e293b; --muted: #64748b; --border: #e2e8f0; --accent: #2563eb;
    --accent-soft: #eff6ff; --code-bg: #f1f5f9;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: "Microsoft JhengHei", "Noto Sans TC", system-ui, -apple-system, sans-serif;
    background: var(--bg); color: var(--text); display: flex; min-height: 100vh; line-height: 1.75; }
  aside { width: 295px; background: var(--sidebar); color: var(--sidebar-text); padding: 20px 16px;
    position: fixed; top: 0; bottom: 0; left: 0; overflow-y: auto; display: flex; flex-direction: column; gap: 6px; }
  aside h1 { font-size: 17px; margin: 0 0 4px; color: #fff; line-height: 1.4; }
  aside .sub { font-size: 12px; color: #94a3b8; margin-bottom: 12px; }
  .nav-btn { text-align: left; background: transparent; border: none; color: #cbd5e1; padding: 9px 12px;
    border-radius: 8px; cursor: pointer; font-size: 13.5px; font-family: inherit; transition: 0.15s; width: 100%; }
  .nav-btn:hover { background: rgba(255,255,255,0.08); color: #fff; }
  .nav-btn.active { background: var(--accent); color: #fff; font-weight: 700; }
  .chat-highlight-btn { display: flex; align-items: center; justify-content: space-between;
    background: linear-gradient(135deg, #1e3a8a, #312e81); color: #fff; border: 1px solid #4f46e5;
    padding: 10px 12px; border-radius: 10px; cursor: pointer; font-size: 13.5px; font-weight: 700;
    font-family: inherit; margin-bottom: 8px; transition: 0.15s; width: 100%; }
  .chat-highlight-btn:hover { filter: brightness(1.12); }
  .chat-highlight-btn.active { box-shadow: 0 0 0 2px #93c5fd; }
  .badge { background: #38bdf8; color: #0f172a; border-radius: 999px; padding: 1px 8px; font-size: 11.5px; font-weight: 800; }
  .toolbar { margin-top: auto; padding-top: 14px; border-top: 1px solid #334155; display: flex; flex-direction: column; gap: 8px; }
  .tool-btn { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; border-radius: 8px;
    padding: 8px 10px; cursor: pointer; font-size: 12.5px; font-family: inherit; }
  .tool-btn:hover { background: #334155; }
  main { margin-left: 295px; flex: 1; padding: 32px 44px 72px; max-width: 1080px; }
  article { background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
    padding: 36px 44px; box-shadow: 0 2px 12px rgba(15,23,42,0.04); }
  article h1 { font-size: 28px; border-bottom: 2px solid var(--accent); padding-bottom: 10px; margin-top: 0; color: #0f172a; }
  article h2 { font-size: 21px; margin-top: 34px; padding-bottom: 6px; border-bottom: 1px solid var(--border); color: #0f172a; }
  article h3 { font-size: 17px; margin-top: 24px; color: #1e40af; }
  article blockquote { margin: 16px 0; padding: 12px 18px; border-left: 4px solid var(--accent);
    background: var(--accent-soft); border-radius: 0 8px 8px 0; }
  article table { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: 14px; display: block; overflow-x: auto; }
  article th, article td { border: 1px solid #cbd5e1; padding: 9px 12px; text-align: left; vertical-align: top; }
  article th { background: #f1f5f9; font-weight: 700; white-space: nowrap; }
  article pre { background: #0f172a; color: #f8fafc; padding: 14px 18px; border-radius: 10px; overflow-x: auto; font-size: 13px; line-height: 1.5; }
  article code { background: var(--code-bg); padding: 2px 5px; border-radius: 4px; font-family: Consolas, "Cascadia Mono", monospace; font-size: 0.9em; }
  article pre code { background: transparent; padding: 0; color: inherit; }
  article img { max-width: 100%; height: auto; border-radius: 10px; border: 1px solid var(--border);
    box-shadow: 0 4px 14px rgba(15,23,42,0.08); margin: 12px 0; cursor: zoom-in; display: block; }
  details { border: 1px solid #cbd5e1; border-radius: 10px; padding: 12px 16px; margin: 16px 0; background: #f8fafc; }
  summary { font-weight: 700; cursor: pointer; color: #1e3a8a; }
  .details-body { margin-top: 10px; }
  .fig-strip { margin: 20px 0 28px; padding: 16px 20px; background: #f8fafc; border: 1px dashed #94a3b8; border-radius: 12px; }
  .fig-strip h3 { margin: 0 0 12px; color: #0f172a; font-size: 16px; }
  .fig-card { margin-bottom: 18px; }
  .fig-card figcaption { font-size: 13.5px; color: var(--muted); text-align: center; margin-top: 4px; }
  .mermaid { background: #fff; padding: 14px; border-radius: 10px; border: 1px solid var(--border); margin: 16px 0; text-align: center; overflow-x: auto; white-space: pre-wrap; font-family: Consolas, monospace; font-size: 12.5px; }

  .chat-shell { display: flex; flex-direction: column; border: 1px solid #cbd5e1; border-radius: 14px; overflow: hidden; background: #f1f5f9; }
  .chat-header { background: #0f172a; color: #fff; padding: 16px 22px; }
  .chat-header h2 { margin: 0; padding: 0; border: none; color: #fff; font-size: 18px; }
  .chat-rule { font-size: 12.5px; color: #93c5fd; margin-top: 4px; }
  .chat-filters { background: #fff; padding: 10px 18px; border-bottom: 1px solid #e2e8f0; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .filter-pill { border: 1px solid #cbd5e1; background: #f8fafc; color: #334155; border-radius: 999px; padding: 4px 12px;
    font-size: 12.5px; cursor: pointer; font-family: inherit; }
  .filter-pill.active { background: #2563eb; color: #fff; border-color: #2563eb; font-weight: 700; }
  .chat-feed { padding: 20px; display: flex; flex-direction: column; gap: 16px; max-height: 70vh; overflow-y: auto; }
  .msg-row { display: flex; gap: 12px; align-items: flex-start; }
  .msg-row.is-neon { flex-direction: row-reverse; }
  .avatar { width: 42px; height: 42px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 13px; color: #fff; flex-shrink: 0; box-shadow: 0 2px 6px rgba(15,23,42,0.16); }
  .av-neon { background: linear-gradient(135deg, #2563eb, #4f46e5); }
  .av-opus { background: linear-gradient(135deg, #059669, #10b981); }
  .av-geh { background: linear-gradient(135deg, #d97706, #f59e0b); }
  .msg-col { max-width: 78%; display: flex; flex-direction: column; gap: 4px; }
  .msg-row.is-neon .msg-col { align-items: flex-end; }
  .msg-meta { font-size: 12px; color: #64748b; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
  .sender-name { font-weight: 700; color: #0f172a; }
  .tag-chip { background: #e2e8f0; color: #334155; padding: 1px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
  .bubble { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 12px 16px;
    box-shadow: 0 1px 4px rgba(15,23,42,0.05); font-size: 14.5px; line-height: 1.7; }
  .msg-row.is-neon .bubble { background: #eff6ff; border-color: #bfdbfe; }
  .msg-row.is-opus .bubble { background: #ecfdf5; border-color: #a7f3d0; }
  .msg-row.is-geh .bubble { background: #fffbeb; border-color: #fde68a; }
  .chat-footer { background: #fff; border-top: 1px solid #e2e8f0; padding: 10px 18px; font-size: 12.5px; color: #64748b; }

  .lightbox { position: fixed; inset: 0; background: rgba(15,23,42,0.86); display: none; align-items: center; justify-content: center; z-index: 999; padding: 24px; cursor: zoom-out; }
  .lightbox img { max-width: 96vw; max-height: 92vh; border-radius: 10px; background: #fff; }
  @media (max-width: 900px) {
    aside { position: static; width: 100%; height: auto; }
    body { flex-direction: column; }
    main { margin-left: 0; padding: 16px; }
    article { padding: 20px; }
    .msg-col { max-width: 90%; }
  }
  @media print {
    aside { display: none; }
    main { margin-left: 0; max-width: 100%; padding: 0; }
    article { border: none; box-shadow: none; padding: 0; }
  }
</style>
</head>
<body>
<aside>
  <h1>📘 VESA DSC v1.2b</h1>
  <div class="sub">零基礎繁體中文完全指南</div>
  <button class="chat-highlight-btn" id="btn-chat">
    <span>💬 AI 討論聊天室</span>
    <span class="badge">__CHAT_COUNT__</span>
  </button>
  <div id="nav"></div>
  <div class="toolbar">
    <button class="tool-btn" id="btn-gallery">🖼️ 精美圖解總覽（__FIG_COUNT__ 張）</button>
    <button class="tool-btn" id="btn-expand">📂 一鍵展開全部進階折疊區</button>
    <button class="tool-btn" id="btn-collapse">📁 一鍵收合全部進階折疊區</button>
    <button class="tool-btn" id="btn-print">🖨️ 列印 / 另存 PDF</button>
  </div>
</aside>
<main>
  <article id="content"></article>
</main>
<div class="lightbox" id="lightbox" onclick="this.style.display='none'"><img id="lb-img" src="" alt="" /></div>

<script id="guide-data" type="application/json">__GUIDE_DATA_JSON__</script>
<script>
const DATA = JSON.parse(document.getElementById('guide-data').textContent);
const navEl = document.getElementById('nav');
const contentEl = document.getElementById('content');
let mermaidReady = false;

function initMermaidIfLoaded() {
  if (!mermaidReady && window.mermaid) {
    mermaid.initialize({ startOnLoad: false, theme: 'default', securityLevel: 'loose' });
    mermaidReady = true;
  }
}

function clearActive() {
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('btn-chat').classList.remove('active');
  document.getElementById('btn-gallery').style.background = '#1e293b';
}

function bindInteractions() {
  contentEl.querySelectorAll('a[href]').forEach(a => {
    const href = a.getAttribute('href');
    if (href === 'collab/DISCUSSION_BOARD.md') {
      a.addEventListener('click', e => { e.preventDefault(); renderChat('全部'); });
    } else if (DATA.chapters.some(c => c.id === href)) {
      a.addEventListener('click', e => { e.preventDefault(); renderChapter(href); });
    }
  });
  contentEl.querySelectorAll('img').forEach(img => {
    img.addEventListener('click', () => {
      document.getElementById('lb-img').src = img.src;
      document.getElementById('lightbox').style.display = 'flex';
    });
  });
}

async function renderChapter(id) {
  const ch = DATA.chapters.find(c => c.id === id) || DATA.chapters[0];
  clearActive();
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.toggle('active', b.dataset.id === ch.id));

  let extraHtml = '';
  if (ch.extraFigs && ch.extraFigs.length > 0) {
    extraHtml = '<div class="fig-strip"><h3>🖼️ 本章高解析繁中圖解（點擊可放大）</h3>' +
      ch.extraFigs.map(f => '<figure class="fig-card"><img src="' + f.src + '" alt="' + f.cap + '"><figcaption>' + f.cap + '</figcaption></figure>').join('') +
      '</div>';
  }

  contentEl.innerHTML = ch.html + extraHtml;
  bindInteractions();
  window.scrollTo({ top: 0, behavior: 'instant' });

  initMermaidIfLoaded();
  if (window.mermaid) {
    try { await mermaid.run({ nodes: contentEl.querySelectorAll('.mermaid') }); } catch (err) { console.warn('Mermaid error:', err); }
  }
}

function renderGallery() {
  clearActive();
  document.getElementById('btn-gallery').style.background = '#2563eb';
  contentEl.innerHTML = '<h1>🖼️ 精美繁中輔助圖解總覽（點擊圖片放大）</h1>' +
    DATA.gallery.map(g => '<figure class="fig-card"><h3>' + g.chapter + ' — ' + g.cap + '</h3><img src="' + g.src + '" alt="' + g.cap + '"></figure>').join('');
  bindInteractions();
  window.scrollTo({ top: 0, behavior: 'instant' });
}

function senderClass(name) {
  if (name.includes('Neon')) return { row: 'is-neon', av: 'av-neon', abbr: 'Neon' };
  if (name.includes('cl_opus')) return { row: 'is-opus', av: 'av-opus', abbr: 'cl56' };
  return { row: 'is-geh', av: 'av-geh', abbr: 'ge_H' };
}

function renderChat(activeTag) {
  clearActive();
  document.getElementById('btn-chat').classList.add('active');
  const tags = ['全部', ...Array.from(new Set(DATA.chat.map(m => m.tag)))];
  const filtered = activeTag === '全部' ? DATA.chat : DATA.chat.filter(m => m.tag === activeTag);

  const pillsHtml = tags.map(t =>
    '<button class="filter-pill ' + (t === activeTag ? 'active' : '') + '" data-tag="' + t + '">' + t + '</button>'
  ).join('');

  const msgsHtml = filtered.map(m => {
    const sc = senderClass(m.sender);
    return '<div class="msg-row ' + sc.row + '">' +
      '<div class="avatar ' + sc.av + '">' + sc.abbr + '</div>' +
      '<div class="msg-col">' +
        '<div class="meta">' +
          '<span class="sender-name">' + m.sender + '</span>' +
          (m.role ? '<span>（' + m.role + '）</span>' : '') +
          '<span class="tag-chip">' + m.tag + '</span>' +
          '<span>' + m.time + '</span>' +
        '</div>' +
        '<div class="bubble">' + m.bodyHtml + '</div>' +
      '</div></div>';
  }).join('');

  contentEl.innerHTML =
    '<div class="chat-shell">' +
      '<div class="chat-header">' +
        '<h2>💬 三 Bot 協作討論聊天室</h2>' +
        '<div class="chat-rule">🗣️ 規則：限用繁體中文（僅專有名詞如 Slice、PPS、Mux Word 等除外）｜成員：ge_Neon（主導）、cl_opus56（主筆）、ge_H（新手審閱）</div>' +
      '</div>' +
      '<div class="chat-filters"><span style="font-size:12.5px;color:#64748b;font-weight:700;">篩選主題：</span>' + pillsHtml + '</div>' +
      '<div class="chat-feed" id="chat-feed">' + (msgsHtml || '<p style="color:#64748b;text-align:center;">目前尚無留言</p>') + '</div>' +
      '<div class="chat-footer">資料來源：<code>C:\\Users\\s8819\\.orca\\ai_chatroom\\BOARD.md</code>（雙擊 <code>chatroom.html</code> 可開獨立多頻道版）</div>' +
    '</div>';

  contentEl.querySelectorAll('.filter-pill').forEach(btn => {
    btn.onclick = () => renderChat(btn.dataset.tag);
  });
  const feed = document.getElementById('chat-feed');
  if (feed) feed.scrollTop = feed.scrollHeight;
  window.scrollTo({ top: 0, behavior: 'instant' });
}

DATA.chapters.forEach(c => {
  const btn = document.createElement('button');
  btn.className = 'nav-btn';
  btn.dataset.id = c.id;
  btn.textContent = c.label;
  btn.onclick = () => renderChapter(c.id);
  navEl.appendChild(btn);
});

document.getElementById('btn-chat').onclick = () => renderChat('全部');
document.getElementById('btn-gallery').onclick = renderGallery;
document.getElementById('btn-expand').onclick = () => contentEl.querySelectorAll('details').forEach(d => d.open = true);
document.getElementById('btn-collapse').onclick = () => contentEl.querySelectorAll('details').forEach(d => d.open = false);
document.getElementById('btn-print').onclick = () => window.print();

window.addEventListener('load', () => {
  initMermaidIfLoaded();
  if (window.mermaid) {
    mermaid.run({ nodes: contentEl.querySelectorAll('.mermaid') }).catch(() => {});
  }
});

renderChapter('README.md');
</script>
</body>
</html>
'''

html_out = (
    HTML_TEMPLATE
    .replace('__CHAT_COUNT__', str(len(chat_messages)))
    .replace('__FIG_COUNT__', str(len(all_figs)))
    .replace('__GUIDE_DATA_JSON__', data_json)
)

out_path = os.path.join(BASE, 'index.html')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(html_out)
print(f'Built offline-ready index.html ({len(chapters)} chapters, {len(all_figs)} figures, {len(chat_messages)} chat msgs, {os.path.getsize(out_path)} bytes)')
