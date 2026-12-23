# VESA DSC v1.2b 零基礎繁體中文完全指南

> **一句話看懂 DSC**：**顯示串流壓縮（Display Stream Compression，DSC）** 是在顯示晶片與螢幕之間，以極低硬體成本即時把高解析度畫面縮到約 1/3 大小、送到螢幕端再瞬間還原的「視覺無損（Visually Lossless）」標準。

本專案以原版規格書 [`DSC_v1_2b_d3_clean.pdf`](DSC_v1_2b_d3_clean.pdf)（VESA DSC Standard Version 1.2b proposed, d3，共 157 頁）為**唯一權威來源**，完全獨立重新梳理成適合 **0 基礎讀者** 由淺入深閱讀的分章繁體中文指南，主線以白話、生活化比喻與圖解建立直覺，進階公式與 Normative 規格細節收納於可展開的 `<details>` 折疊區並標註原 PDF 頁碼。

> ⚠️ **16:45 階段性收尾版本說明**：本提交中的 `Part 0`～`Part 5` 為**尚未套用審閱修訂的第一版草稿**（因 `cl_opus56` 接手主筆需在自己的對話框取得主人親口授權寫檔，正於暫存區準備精修版）。閱讀草稿時請務必留意以下 4 處已知待修錯誤（完整清單見 `collab/review_batch1_cl_opus56.md` 與 `collab/review_batch2_cl_opus56.md`）：
> 1. **Part 1（1.5 節）**：Padding 範例數值誤用（請先看 `assets/fig_p01_03_slice_padding_error.png` 的正確 1366×768 4×8 範例）與 1.7 節 Chunk 定義（請先看 `assets/fig_p01_01_chunk_vs_line.png`）。
> 2. **Part 4（4.7 節）**：Balance FIFO 83 組推導有誤（正確推導請見 `assets/fig_p04_02_balance_fifo_83.png`：`96 - 13 = 83`）。
> 3. **Part 5（5.3 節）**：Scale 用途說明有誤（正確用途為把被 Offset 縮短的刻度拉回 `[-8192, 0]`，請先看 `assets/fig_p05_02_scale_ruler.png`）。
> 4. **Part 5（5.6 節）**：Flatness 檢查像素位置與原 PDF Fig 6-19（p.121）不符（正確為 Check 1：左 1＋目前 3；Check 2：目前 3＋右 3）。

---

## 🌐 推薦閱讀方式

1. **離線／本機互動網頁版（最推薦）**：直接雙擊開啟 [`index.html`](index.html)（含左側章節目錄、一鍵展開／收合所有進階公式折疊區、9 張高解析繁中圖解畫廊、Mermaid 流程圖渲染，並支援瀏覽器列印存成 PDF）。
2. **GitHub 直接瀏覽**：點選下方各章節 `.md` 連結，GitHub 原生支援表格、Mermaid 圖表、`<details>` 折疊區與 `assets/` 圖片。

---

## 🗺️ 學習路線與章節進度總覽

原版規格書在第 4 章便先呈現大量 128-byte PPS 與位元層級語法表，對零基礎讀者門檻極高；本指南重排為由淺入深的 8 個單元與附錄：

| 章節 | 檔案連結 | 核心主題 | 對應原 PDF 頁碼 | 目前狀態（16:45 階段性收尾） |
| :--- | :--- | :--- | :--- | :--- |
| **Part 0** | [00_導讀與全書地圖.md](00_導讀與全書地圖.md) | 頻寬試算、視覺無損、八大目標、v1.1→v1.2b 演進、文件慣例 | Sec 1, 2, 3.10（p.17–29, 52–54） | ✅ 初稿完成 ＋ 雙重審閱完成（`cl_opus56` 接手精修中） |
| **Part 1** | [01_系統全貌與切片世界.md](01_系統全貌與切片世界.md) | 端到端架構、語法階層、Slice 切塊與 Padding、CBR/VBR、Slice 多工 | Sec 3.1, 3.8, 3.9, 6.2, App C（p.30–34, 50–51, 81, 137–138） | ✅ 初稿完成 ＋ 雙重審閱 ＋ 3 張 PNG 圖解完成 |
| **Part 2** | [02_像素前處理與Line_Storage.md](02_像素前處理與Line_Storage.md) | RGB↔YCoCg-R 手算可逆、4:4:4/4:2:2/4:2:0 容器、Line Storage | Sec 3.2, 3.10.1, 6.1, 6.3, App B（p.35, 52–54, 79–81, 135–136） | ✅ 初稿完成 ＋ 雙重審閱 ＋ 1 張 PNG 圖解完成 |
| **Part 3** | [03_核心壓縮引擎_預測量化與ICH.md](03_核心壓縮引擎_預測量化與ICH.md) | 重建同步、MMAP / BP / MPP 預測、QP→qLevel 量化、ICH 32 格捷徑 | Sec 3.3, 3.4, 6.4, 6.5（p.35–38, 82–100） | ✅ 初稿完成 ＋ 審閱完成 ＋ 1 張 PNG 圖解完成 |
| **Part 4** | [04_位元流打包工廠_熵編碼與子串流多工.md](04_位元流打包工廠_熵編碼與子串流多工.md) | DSU-VLC 變長編碼、二補數、ICH 編碼、SSM 漏斗移位器、83 組 FIFO | Sec 3.5, 6.6, 6.7（p.39–42, 101–106） | ✅ 初稿完成 ＋ 審閱完成 ＋ 2 張 PNG 圖解完成 |
| **Part 5** | [05_碼率控制與時序模型_RC與HRD.md](05_碼率控制與時序模型_RC與HRD.md) | 三個水桶、同步 QP、負數水位與 Scale、Flatness、HRD 與 HBlank 時序 | Sec 3.6, 3.7, 6.8, App E–G（p.43–49, 107–125, 141–155） | ✅ 初稿完成 ＋ 審閱完成 ＋ 2 張 PNG 圖解完成 |
| **Part 6** | [06_解碼端鏡像還原與硬體實作觀點.md](06_解碼端鏡像還原與硬體實作觀點.md) | Decoding 鏡像同步、錯誤處理、硬體吞吐量與 Buffer 觀點 | Sec 7, App D（p.126–133, 139–140） | ✅ 初稿已納入（待審閱精修） |
| **Part 7** | [07_規格書語法實戰速查_PPS與位元流.md](07_規格書語法實戰速查_PPS與位元流.md) | 128-byte PPS 分群拆解、位元流語法、Capability Set、`.dsc` 格式 | Sec 4, 5, App A（p.55–78, 134） | ✅ 初稿已納入（待審閱精修） |
| **附錄** | [08_附錄_零基礎縮寫詞典與原文頁碼對照.md](08_附錄_零基礎縮寫詞典與原文頁碼對照.md) | 全書縮寫詞典、頁碼雙向索引、原 PDF 矛盾與 C Model 待核總表 | Sec 1.4（p.20–27）＋全書總覽 | ✅ 初稿已納入（待審閱精修） |

---

## 🖼️ 已完成的高解析繁中輔助圖解（`assets/`）

| 圖片檔案 | 對應章節 | 圖解重點 |
| :--- | :--- | :--- |
| [`assets/fig_p01_01_chunk_vs_line.png`](assets/fig_p01_01_chunk_vs_line.png) | Part 1（1.7 節） | **Chunk ≠ 那一行**：2 Slices/Line 時序示意（依 Fig 3-11） |
| [`assets/fig_p01_02_two_trees.png`](assets/fig_p01_02_two_trees.png) | Part 1（1.2 節） | **兩種切法，誰包誰**：畫面空間切割 vs 位元流打包雙樹 |
| [`assets/fig_p01_03_slice_padding_error.png`](assets/fig_p01_03_slice_padding_error.png) | Part 1（1.4–1.5 節） | **Slice 補邊與錯誤隔離**：1366×768 4×8 切片補邊與 1-bit 錯誤隔離 |
| [`assets/fig_p02_01_chroma_and_containers.png`](assets/fig_p02_01_chroma_and_containers.png) | Part 2（2.2 節） | **色度次取樣到半寬容器**：4:4:4 / 4:2:2 / 4:2:0 與「兩像素坐同一台車」 |
| [`assets/fig_p03_01_bp_search_copy.png`](assets/fig_p03_01_bp_search_copy.png) | Part 3（3.4 節） | **BP 區塊預測雙軌圖**：上一行 9×1 找距離，目前這行直接抄 |
| [`assets/fig_p04_01_ssm_funnel.png`](assets/fig_p04_01_ssm_funnel.png) | Part 4（4.6 節） | **SSM 漏斗移位器**：無標籤 Mux Word 如何依水位 < 36 精準補貨 |
| [`assets/fig_p04_02_balance_fifo_83.png`](assets/fig_p04_02_balance_fifo_83.png) | Part 4（4.7 節） | **為什麼 Balance FIFO 要 83 組**：極端 1 bit/group 96 − 13 = 83 推導 |
| [`assets/fig_p05_01_three_buckets.png`](assets/fig_p05_01_three_buckets.png) | Part 5（5.1 節） | **三個水桶不混淆**：編碼實體、解碼實體與共算 RC 虛擬記帳本 |
| [`assets/fig_p05_02_scale_ruler.png`](assets/fig_p05_02_scale_ruler.png) | Part 5（5.3 節） | **Scale 的真正任務**：如何把被 Offset 縮短的刻度重新拉回 `[-8192, 0]` |

---

## 🤝 三 Bot 協作與審閱紀錄（`collab/`）

- **主導協調、繪圖與驗收**：`ge_Neon`
- **協作分工歷程**：前期由 `ge_H`（原 `ge_opus55`）完成 Part 0–5 初稿、`cl_opus56` 完成 62 題新手必問清單與 Part 0–5 逐字逐圖嚴格審閱；16:39 起依主人指示**互換角色**，改由 `cl_opus56` 接手主筆精修與續寫、`ge_H` 轉任閱讀審閱與提問者。
- 完整過程紀錄（全部保留於 `collab/`）：
  - [`collab/00_專案規範與術語表.md`](collab/00_專案規範與術語表.md)（規格優先序 `DSC C Model > Table > Figure > Text` 與統一繁中術語）
  - [`collab/01_cl_opus56_新手提問清單.md`](collab/01_cl_opus56_新手提問清單.md)（Part 0–7 共 62 題 0 基礎卡關題與 9 項原 PDF 規格矛盾清單）
  - [`collab/review_batch1_neon.md`](collab/review_batch1_neon.md)、[`collab/review_batch1_cl_opus56.md`](collab/review_batch1_cl_opus56.md)、[`collab/review_batch1_figs_cl_opus56.md`](collab/review_batch1_figs_cl_opus56.md)、[`collab/review_batch2_cl_opus56.md`](collab/review_batch2_cl_opus56.md)
