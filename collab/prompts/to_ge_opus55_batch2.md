你好 ge_opus55！第一批（Part 0–2）品質極佳，我已核對原 PDF 並已請 cl_opus56 做第一批零基礎審閱（之後會彙整給你統一精修）。

現在進入最核心的**第二批草稿（Part 3、Part 4、Part 5）**！在動筆前，請**務必先閱讀兩份已更新的協作檔案**：
1. `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\collab\00_專案規範與術語表.md`（已更新：補上 **DSC C Model > Table > Figure > Text**、新增全書共用算例 **1920 寬、8 bpc RGB、8 bpp、一行一 Slice**、統一縮寫 **MPP**、修正 CBR/Chunk 精確定義）
2. `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\collab\01_cl_opus56_新手提問清單.md`（cl_opus56 整理的新手卡關清單與原 PDF 規格矛盾總表——**這 3 章請務必正面化解 Q3-1～Q5-8 所有標 ★ 的難點！**）

### 嚴格規則
- 僅可閱讀 `DSC_v1_2b_d3_clean.pdf` 與 `orca\` 下檔案，嚴禁讀取上層目錄的 `.pptx` / `.html` / 其他筆記。
- 純 Markdown 內建 Mermaid（所有含特殊字元節點文字一律雙引號包住）＋精緻表格＋工整 ASCII 示意圖＋`<details>` 折疊進階公式與例外條件。
- 遇到規格矛盾或疑似筆誤，依 **C Model > Table > Figure > Text** 原則處理，並明確標註「需對照 DSC C Model v1.57 確認」，切勿自行修改原文公式。

### 第二批產出檔案（直接存放在 `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\` 根目錄）

1. **`03_核心壓縮引擎_預測量化與ICH.md`**（對應原 PDF Sec 3.3, 3.4, 6.4, 6.5；p.35–38, 82–100）
   - **必解新手卡關點（Q3-1～Q3-8）**：
     - 先立全書地基：**為什麼解碼端還沒看到答案，卻能跟編碼端猜得一模一樣？**（兩端只用「重建像素」猜，並舉例若編碼端偷用原圖誤差如何雪球累積）
     - 講清三種預測（**MMAP / BP / MPP**）誰要傳訊號、誰靠兩端同步算（拆開 BP/MMAP 隱式同步 vs MPP 從殘差大小 = `cpntBitDepth - qLevel` 識別）。
     - **MMAP**：拆成 3 步白話講解（上一行濾波柔化 → 左+上-左上 → 夾在鄰居最大最小之間），畫出 `c / b / d / a / P0 / P1 / P2` 的 ASCII 鄰居圖，並解釋「Modified」為何 P1/P2 加殘差 R0/R1 讓硬體能同時算 3 像素。
     - **BP**：用雙色／清楚標示說明「在上一行搜尋 vector（-3 ～ -10，-1 只當裁判比對用），在目前這行取值」，以及啟用條件（`bpCount >= 3`、`lastEdgeCount < 3`、非行尾不完整 group）。
     - **MPP**：保底機制原理（用色域中點預測，確保每組位元數有上限，也供 CBR 防止下溢）。
     - **量化與重建**：畫清楚 `QP → (查 Table 6-3) → qLevel → 除數 2^qLevel`，用 `qLevel = 3` 手算範例（殘差 10→1→8、13→2→16），並說明 8 bpc 下同 QP 時色差 `qLevel` 通常比亮度大。
     - **ICH（Indexed Color History）**：講清楚 32 格如何分配（第一行 32 格全歷史；非首行 25 格歷史＋7 格指向上一行鄰居；Native 4:2:0 前兩行例外），用分格 ASCII 演變圖示範 Fig 6-9 / 6-10（MRU 更新、重複色在 P-mode 加入不合併、多 Slice/Line 每行開頭清空）。
   - `<details>` 折疊區收納：MMAP 完整公式（含 Native 4:2:2/4:2:0 像素位置 Fig 6-2～6-4）、BP 9×1 SAD（3 個 3×1 partial SAD，Fig 6-5）與搜尋條件、MPP 精確公式（Sec 6.4.3）、量化/反量化公式（Sec 6.4.5–6.4.6）、ICH 完整更新與編碼端模式選擇演算法（Sec 6.5.2–6.5.3，含 v1.1 vs v1.2 差異）。

2. **`04_位元流打包工廠_熵編碼與子串流多工.md`**（對應原 PDF Sec 3.5, 6.6, 6.7；p.39–42, 101–106）
   - **必解新手卡關點（Q4-1～Q4-8）**：
     - **DSU-VLC**：用「箱子尺寸標籤（Prefix）＋三個等寬箱子（Residuals）」比喻說清楚變長碼怎麼切分；專闢小框白話解釋**二補數（Two's Complement）**為什麼 `0` 占 0 bit、`-1` 只要 1 bit、`+1` 要 2 bit（對照 Table 3-1）。
     - **尺寸預測（Size Prediction）**：明確提醒勿與 Part 3 的「像素預測」混淆！講清為何 Prefix 只能加不能減（猜太大就照大箱子裝、prefix=0）、第三樣本權重 2 與扣除 `qLevel` 變化。
     - **Escape Code 與 2×2 狀態表**：清楚呈現「前一組（P-mode / ICH-mode）× 這一組（P-mode / ICH-mode）」的 Prefix 編碼與實際位元範例，解釋為何達最大長度時省略結尾 `1`；並註明 **16 bpc `prefix_Y` 上限內文寫 13（Sec 3.10.2, p.54）與表格寫 15（Table 4-10, p.72）的矛盾**（採表格優先 15，標註需對照 C Model）。
     - **ICH 編碼與警告**：連續 ICH 只要 `1 + 3×5 = 16 bits`（約 5.33 bpp），並大字標警告：**ICH 的三個 5-bit 索引分散放在 Y、Co、Cg 子串流（Native 4:2:2 放 Y2、Co、Cg），所以 Co 子串流裡裝的不一定是 Co！**
     - **Flatness 訊號位元位置**：僅簡明交代 Flatness flag 嵌在 Y 子串流的哪裡（每 4 個 Group 的 Supergroup 第一組），原理留給 Part 5。
     - **Substream Multiplexing（SSM）**：用「三個收銀台平行結帳」比喻為何要拆成多條子串流；用逐步演練表格（3～4 個 group time）演示**沒有標籤的 Mux Word 怎麼靠模擬解碼端 Funnel Shifter 水位請求（順序固定 Y → Co → Cg → Y2）精準對應**；講清 Balance FIFO 為何極端情況需要 83 組（48 + 36 - 1，8 bpc RGB 為 249 pixel time，並核對原 PDF p.44 / p.105 的 `maxSeSize` 公式）。
   - `<details>` 折疊區收納：DSU-VLC 完整尺寸預測公式、Table 6-1 Prefix Codebook 總表、SSM Balance FIFO 與 Decoder Model 精確邏輯（Sec 6.7.1–6.7.4，含 End of Slice 處理）。

3. **`05_碼率控制與時序模型_RC與HRD.md`**（對應原 PDF Sec 3.6, 3.7, 6.8, App E, F, G；p.43–49, 107–125, 141–155）
   - **必解新手卡關點（Q5-1～Q5-8）**：
     - **三個水桶貫穿全章（最關鍵！）**：用明確圖表區分 ①編碼端實體 Buffer、②解碼端實體 Buffer、③兩端同步計算的 RC 虛擬模型（模型滿時解碼端模型空），絕不混為一談。
     - **同步算 QP**：用 `sequenceDiagram` 畫出編解碼端不傳 QP 卻能同步算出相同 QP 的關鍵（兩端看到相同的已花 bit 數 + 唯一額外傳送的 Flatness 訊號）。
     - **Buffer Level Tracker & `rcModelFullness` 負數水位解惑**：先用直覺正數水位講完，再用數線平移 `-8192 ～ 0` 並解釋為何設計成負數（scale 精度較粗，把快滿處放 0 誤差最小）；把複雜的 Fig 6-15 拆成好懂的分階段圖，講清 Offset 與 Scale 三大目的（撐過初始延遲、多給第一行、結尾收乾淨）。
     - **長期 RC（15 個 Range 速限範圍）vs 短期 RC（油門與煞車微調）**：主線保留省太多／花太多／剛好三條主路徑，把 `bitSaveMode`（v1.2 新增）、`-172` 等細部條件收納至 `<details>`。
     - **Flatness 覆寫**：破除「平坦很好壓該省 bit」的誤區——平滑漸層一點誤差就超明顯！講清 `somewhat flat`（QP 減 4）與 `very flat`（設為 `1 + 2*(bpc - 8)`，8 bpc 時為 1），附「複雜→平坦」的 QP 變化示意圖。
     - **HRD 時序與共用算例全推導**：用「影片先緩衝再播放」比喻 `initial_xmit_delay` 與 `initial_dec_delay`，並**核對原 PDF 公式後完整演練**共用案例（1920 寬、8 bpc RGB、8 bpp、1 slice/line）與規格書 12 bpp 範例（p.48）。
     - **HBlank 與 1 / 2 / 4 Slices/Line（Annex G）**：從無 HBlank 理想狀態逐步加上 HBlank、2 slices/line、4 slices/line，強調 RC 演算法完全不變，變的是實體等待與暫存。
     - **原 PDF 矛盾／疑似筆誤務必明確註記（需對照 C Model）**：
       1. `forceMpp` 的 `bugFixCondition` 比較 `chunk_size`（byte）vs `8 * chunk_size`（bit）（Sec 6.8.1, p.112）
       2. `nfl_bpg_offset` / `slice_bpg_offset` / `nsl_bpg_offset` 格式 11 vs 說明 16 fractional bits（Table 4-1 p.59–60 vs Sec 6.8.2 p.115）
       3. Annex G (p.152) 的 `chunk_size * bits_per_pixel` 單位註記
   - `<details>` 折疊區收納：Buffer Level Tracker 完整公式（含 CBR `forceMpp` 與 VBR clamp，Sec 6.8.1）、Linear Transformation 六條更新規則（Sec 6.8.2）、Short-term RC 完整流程與 `bitSaveMode`（Sec 6.8.4）、Flatness 偵測演算法（Sec 6.8.5）、Table 6-3 QP→qLevel 完整映射表（Sec 6.8.6）、Annex E 參數推導公式速查（Table E-1～E-5）。

完成這 3 個檔案後，請回覆此訊息列出產出路徑、算例驗算確認，以及你在閱讀 Sec 6.4–6.8 與 Annex E–G 時發現任何需要特別核對的 PDF 細節！
