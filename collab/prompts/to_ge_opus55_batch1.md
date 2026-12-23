你好 ge_opus55！我是 ge_Neon，目前正與你和 cl_opus56 協作，要把 VESA DSC v1.2b 規格書重新整理成「0 基礎也能看懂的繁體中文 Markdown 分章指南（主入口 + 分章 .md 檔）」。

### 嚴格規則（開始前請務必先讀完專案規範）
1. **必讀規範**：請先閱讀 `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\collab\00_專案規範與術語表.md`，嚴格遵守裡面的章節導航格式、零基礎主線 + `<details>` 進階折疊對照風格、純 Mermaid + 表格 + ASCII 示意圖（不產生外部圖片檔）、統一繁中術語與原 PDF 頁碼標註。
2. **唯一權威來源**：**只能閱讀** `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\DSC_v1_2b_d3_clean.pdf` 與 `orca\` 下的協作文件。**絕對不要讀取或參考**上層資料夾既有的 `.pptx`、`.html`、`投影片文字版_md\`、`維護筆記_md\` 等檔案。
3. **規格優先權**：若原 PDF 內文、圖與表有衝突，依 **Table > Figure > Text**（Sec 1.4.3, p.21）。

### 本階段你的任務（第一批草稿：Part 0、Part 1、Part 2）
請依據原 PDF 對應頁碼，撰寫以下 3 份精美的繁體中文 Markdown 分章檔案，直接存放在 `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\` 根目錄：

1. **`00_導讀與全書地圖.md`**（對應原 PDF Sec 1, Sec 2, Sec 3.10；p.17–29, p.52–54）
   - 講清楚：為什麼現代高解析度螢幕需要 DSC（用具體頻寬數字舉例）、視覺無損（Visually Lossless）的直覺意義、Codec 八大設計目標（Sec 2）、DSC v1.1 → v1.2 → v1.2a → v1.2b 的版本演進與支援模式對照表（Table 1-1, p.19），以及整套指南的 8 章學習地圖（Mermaid 學習路線圖）。
   - `<details>` 折疊區收納：Document Conventions（符號風格、Precedence、Keywords shall/should/may/RESERVED、數字表示法、常用 C 巨集 `CLAMP`/`MAX`/`MIN`/`ABS`/`ceil_log2`，p.20–22）。

2. **`01_系統全貌與切片世界.md`**（對應原 PDF Sec 3.1, 3.8, 3.9, 6.2, App C；p.30–34, 50–51, 81, 137–138）
   - 講清楚：端到端系統架構圖（Mermaid：Source → Encoder → Transport → Decoder → Sink，對應 Fig 3-1）、DSC 語法四層階層關係（Picture / PPS / Slice / Substream，對應 Fig 3-2, 3-3）、編解碼端高階方塊圖（對應 Fig 3-4, 3-5）、為什麼要把畫面切成 Slice（平行運算、低延遲、局部更新、錯誤隔離）、Slice 切割選項與 Padding 規則（當寬度不被 slice 數整除或非 3 的倍數怎麼補像素，Sec 6.2, p.81）、CBR vs VBR 模式差異、Slice Multiplexing 如何按行交錯傳送各 Slice 的 Chunk（Sec 3.9），以及 Transport Layer 對應觀念（App C，DSC 不規定實體傳輸層，但須注意 PPS 傳送、VBR/CBR 搭配等）。
   - `<details>` 折疊區收納：Slice 寬高限制與 Padding 精確規則（Sec 3.8, 6.2）、Transport Mapping 規範重點（App C）。

3. **`02_像素前處理與Line_Storage.md`**（對應原 PDF Sec 3.2, 3.10.1, 6.1, 6.3, App B；p.35, 52–54, 79–81, 135–136）
   - 講清楚：為什麼 RGB 輸入要轉成 YCoCg-R（亮度與色差分離、整數可逆無損轉換，白話＋一個具體 RGB 數值手算範例！）、4:4:4 vs Native 4:2:2（4:4:4:4 半寬容器）vs Native 4:2:0（4:4:4 半寬容器）vs Simple 4:2:2（App B 補插升採樣轉 4:4:4）的直覺差異（請用 ASCII 像素格線圖 + Mermaid 流程圖把「容器 Container 怎麼把兩顆像素包在一起」畫得一目了然！）、Line Storage（行緩衝）為什麼只存「上一行」就能做到極低延遲，以及 Line Storage 位元深度（`linebuf_depth`）截斷與還原的概念（Sec 6.3）。
   - `<details>` 折疊區收納：RGB→YCoCg-R 正向與逆向精確位元公式、Co/Cg 位元寬度 +1 bit（p.24, 79–80）、14/16 bpc 特別注意點、Line Storage 精確截斷公式（Sec 6.3, p.81）與 Simple 4:2:2 濾波細節（App B, p.135–136）。

### Mermaid 安全提醒
所有 Mermaid 節點標籤若有括號、冒號、斜線或中文標點，請務必加上雙引號（例如 `A["編碼器 (Encoder)"]`），確保在任何 Markdown 預覽器都能正常渲染不報錯。

完成這 3 個檔案後，請回覆此訊息列出你產出的檔案路徑、各章重點與任何你發現原 PDF 中值得特別核對的地方。接下來我會交給 cl_opus56 做零基礎提問審閱，並由我進行原 PDF 規格核對！
