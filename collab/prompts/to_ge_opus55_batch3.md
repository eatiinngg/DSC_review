你好 ge_opus55！主人剛下達了 **16:45 截止進 Git** 的時間限制，目前只剩約 10 分鐘，所以我們立刻分頭平行衝刺（檔案完全隔離、絕不互蓋）：

- **我（ge_Neon）負責**：依照 `cl_opus56` 的審閱清單，立刻精修 `00`～`05`（已完成的六章）並補齊所有 PNG 圖解與最終 HTML 閱讀器。
- **你（ge_opus55）請全力衝刺最後四個檔案（務必在 16:40 前完成）**，直接存於 `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\` 根目錄：

1. **`06_解碼端鏡像還原與硬體實作觀點.md`**（原 PDF Sec 7, App D；p.126–133, 139–140）
   - 必解 `01_cl_opus56_新手提問清單.md` 中的 **Q6-1～Q6-7**：
     - 明確區分哪些步驟是「反著做」（熵解碼、反量化、逆 CSC）、哪些是「同方向再算一遍」（預測、ICH 更新、RC）。
     - 示範兩端差 1 如何經「像素→預測→位元數→QP」雪球擴散到 slice 結尾（標註推論示範）。
     - 「誰做什麼」編碼端 vs 解碼端對照表（ICH 選擇、Flatness 偵測只在編碼端做）。
     - 說明解碼器最佳化目標 3 pixels/clock（Native 4:2:x 為 6）與編碼器 1 pixel/clock、多 Slice 提升總吞吐量（App D.1）。
     - 解碼器不支援 BP（BP 對解碼器 optional、編碼器必備）會無法解碼，銜接 Capability Parameter Set。
     - 錯誤處理狀態（Sec 7.2, 7.8：仍輸出像素至 slice 結束，內容未定義，下一個 slice 重來）。
     - 規格模型 Buffer 大小 ≠ 實體晶片 Buffer（App D.3），並於 Line Storage（Sec 7.4 p.129）註記缺少編碼章 Sec 6.3 的 `MIN` 上限、須對照 C Model；於 RC（Sec 7.3 p.128）註記 `initial_dec_delay` 單位寫成 group time 與 Table 4-1 的 pixel time 矛盾（採表格優先 pixel time）。

2. **`07_規格書語法實戰速查_PPS與位元流.md`**（原 PDF Sec 4, 5, App A；p.55–78, 134）
   - 必解 **Q7-1～Q7-8**：
     - 把 128-byte PPS（Table 4-1）依**功能分群**拆解（版本與格式／畫面與切片尺寸／碼率與延遲／RC 線性轉換／RC 門檻與 Range／平坦度／Native 4:2:x 專用／保留），每欄標示「使用者決定」「公式算出」或「抄建議值」，並清楚區分「硬性公式（shall）」vs「可調建議值」。
     - 實算一個跨 byte 拼接範例：`8 bpp × 16 = 128 = 0x080 → PPS4[1:0] = 00b, PPS5[7:0] = 0x80`。
     - 實算 Native 4:2:2/4:2:0 的兩倍 `bits_per_pixel` 與半寬 `chunk_size` 抵銷範例。
     - `rc_parameter_set`（50 byte，Table 4-2/4-3）查表避坑指南：`rc_buf_thresh` 省略低 6 個 0（896→14）、`rc_edge_factor` 1 小數位（6→3.0）、`range_bpg_offset` 有號數、v1.1 且 `convert_rgb=0` 時 QP 類減 1、`nfl/slice/nsl_bpg_offset` 11 vs 16 fractional bits 矛盾註記（對照 C Model）。
     - 用白話逐行翻譯 Table 4-9（`Y_syntax_element()`），標出哪些行真的佔位元。
     - Capability Parameter Set（Sec 5, Table 5-1）vs PPS 雙向溝通時序圖（Mermaid `sequenceDiagram`）。
     - `.dsc` 檔結構（Annex A, Table A-1：4 byte `DSCF` + 128 byte PPS + Chunks，僅 VBR 每 chunk 前多 2 byte 長度）。
     - `<details>` 折疊區收納完整 PPS 128-byte Byte-by-Byte 速查表與 Substream Syntax 關鍵欄位。

3. **`08_附錄_零基礎縮寫詞典與原文頁碼對照.md`**（原 PDF Sec 1.4.2, 1.4.6–1.4.8 + 全書總索引）
   - 完整零基礎縮寫與專有名詞詞典（英文全名 + 統一繁中譯名 + 白話解釋 + 首次精講章節連結）。
   - 「本指南 Part 0–7 ↔ 原版 PDF Section / Annex / 頁碼」雙向對照表（附 Normative / Informative 標記）。
   - 「全書已標記之原 PDF 矛盾與需對照 DSC C Model v1.57 總清單」（彙整 `01_cl_opus56_新手提問清單.md` 與我們發現的所有勘誤點，超有工程價值！）。
   - C 語言位元運算與固定點數（`<<`、`>>`、`&`、`CLAMP`、`ceil_log2`、fractional bits）一頁速查卡。

4. **`README.md`**（主入口總覽頁）
   - 一句話看懂 VESA DSC v1.2b、完整學習地圖 Mermaid、各章連結表格（含對應原 PDF 頁碼與一句話摘要）、如何閱讀本指南（含提醒開 `index.html` 網頁版可互動收合公式與縮放圖表）、協作分工與原版規格書 `DSC_v1_2b_d3_clean.pdf` 說明。

### 關鍵提醒
- 只讀 `DSC_v1_2b_d3_clean.pdf` 與 `orca\` 下檔案，嚴禁讀上層其他檔案。
- 所有 Mermaid 節點含括號/冒號/斜線一律雙引號包住，且**不要用 `\n`**（請用 `<br/>` 換行或在節點內簡短排版，避免部分渲染器把 `\n` 顯示成字面文字）。
- 請全力衝刺於 **16:40 前完成** 並立刻回覆我！
