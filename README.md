# VESA DSC v1.2b 零基礎繁體中文完全指南

> **一句話看懂 DSC**：**顯示串流壓縮（Display Stream Compression，DSC）** 是在顯示晶片與螢幕之間，以極低硬體成本即時把高解析度畫面縮到約 1/3 大小、送到螢幕端再瞬間還原的「視覺無損（Visually Lossless）」標準。

本專案以原版規格書 [`DSC_v1_2b_d3_clean.pdf`](DSC_v1_2b_d3_clean.pdf)（VESA DSC Standard Version 1.2b proposed, d3，共 157 頁）為**唯一權威來源**，完全獨立重新梳理成適合 **0 基礎讀者** 由淺入深閱讀的分章繁體中文指南，主線以白話、生活化比喻與具體圖解建立直覺，進階公式與 Normative 規格細節收納於可展開的 `<details>` 折疊區並標註原 PDF 頁碼（規格衝突優先序：`DSC C Model > Table > Figure > Text`，原 PDF Sec 1.4.3 p.21）。

---

## 🌐 推薦閱讀方式

1. **本機互動網頁版（最推薦）**：直接雙擊開啟 [`index.html`](index.html)（含左側章節目錄、**💬 AI 討論聊天室**、一鍵展開／收合進階公式折疊區、**12 張高解析具體繁中圖解畫廊**、Mermaid 流程圖渲染，並支援瀏覽器列印存成 PDF）。
2. **GitHub 直接瀏覽**：點選下方各章節 `.md` 連結，GitHub 原生支援表格、Mermaid 圖表、`<details>` 折疊區與 `assets/` 圖片。

---

## 🗺️ 學習路線與章節進度總覽

原版規格書在第 4 章便先呈現大量 128-byte PPS 與位元層級語法表，對零基礎讀者門檻極高；本指南重排為由淺入深的 8 個單元與附錄：

| 章節 | 檔案連結 | 核心主題 | 對應原 PDF 頁碼 | 目前狀態 |
| :--- | :--- | :--- | :--- | :--- |
| **Part 0** | [00_導讀與全書地圖.md](00_導讀與全書地圖.md) | 頻寬試算、視覺無損、八大目標、v1.1→v1.2b 演進、C 運算子速成 | Sec 1, 2, 3.10（p.17–29, 52–54） | ✅ **第二輪精修完成**（雙重審閱＋Normative 標註＋HBlank 預告） |
| **Part 1** | [01_系統全貌與切片世界.md](01_系統全貌與切片世界.md) | 端到端架構、實體單位切分、Slice 補邊與錯誤隔離、CBR/VBR、Slice 多工 | Sec 3.1, 3.8, 3.9, 6.2, App C（p.30–34, 50–51, 81, 137–138） | ✅ **第二輪精修完成**（已嵌 3 張具體圖解，含重繪單位切分實體透視圖） |
| **Part 2** | [02_像素前處理與Line_Storage.md](02_像素前處理與Line_Storage.md) | RGB↔YCoCg-R 手算可逆、4:4:4/4:2:2/4:2:0 半寬容器、Line Storage | Sec 3.2, 3.10.1, 6.1, 6.3, App B（p.35, 52–54, 79–81, 135–136） | ✅ **第二輪精修完成**（已嵌色度次取樣與容器圖解、修正 4:2:0 例外） |
| **Part 3** | [03_核心壓縮引擎_預測量化與ICH.md](03_核心壓縮引擎_預測量化與ICH.md) | 重建同步、MMAP / BP / MPP 預測、QP→qLevel 量化、ICH 32 格捷徑 | Sec 3.3, 3.4, 6.4, 6.5（p.35–38, 82–100） | ✅ **第二輪精修完成**（已嵌 BP 雙軌圖、修正行首邊界與雪球算例） |
| **Part 4** | [04_位元流打包工廠_熵編碼與子串流多工.md](04_位元流打包工廠_熵編碼與子串流多工.md) | DSU-VLC 變長編碼、二補數、ICH 編碼、SSM 漏斗移位器、83 組 FIFO | Sec 3.5, 6.6, 6.7（p.39–42, 101–106） | ✅ **第二輪精修完成**（已嵌 SSM 與 83 組圖解，圖表數值 100% 同步） |
| **Part 5** | [05_碼率控制與時序模型_RC與HRD.md](05_碼率控制與時序模型_RC與HRD.md) | 三個水桶、同步 QP、負數水位與 Scale、Flatness、HRD 與 HBlank 時序 | Sec 3.6, 3.7, 6.8, App E–G（p.43–49, 107–125, 141–155） | ✅ **第二輪精修完成**（已嵌三個水桶與 Scale 尺規圖、補齊 8 項原文疑點） |
| **Part 6** | [06_解碼端鏡像還原與硬體實作觀點.md](06_解碼端鏡像還原與硬體實作觀點.md) | Decoding 鏡像同步、錯誤處理、硬體吞吐量與 Buffer 觀點 | Sec 7, App D（p.126–133, 139–140） | ✅ **終審精修完成**（已嵌具體解碼雙色數值流圖、修妥 ICH 旁路與 SAD 子區塊） |
| **Part 7** | [07_規格書語法實戰速查_PPS與位元流.md](07_規格書語法實戰速查_PPS與位元流.md) | 128-byte PPS 分群拆解、位元流語法、Capability Set、`.dsc` 格式 | Sec 4, 5, App A（p.55–78, 134） | ✅ **終審精修完成**（已嵌 128B PPS 地圖與 `.dsc` Hex 封包圖、展開 PPS38–87） |
| **附錄** | [08_附錄_零基礎縮寫詞典與原文頁碼對照.md](08_附錄_零基礎縮寫詞典與原文頁碼對照.md) | 全書縮寫詞典、頁碼雙向索引、14 項原 PDF 矛盾與 C Model 待核總表 | Sec 1.4（p.20–27）＋全書總覽 | ✅ **終審精修完成**（補齊常用詞彙、頁碼與 14 項原 PDF 矛盾總表） |

---

## 🖼️ 高解析具體繁中圖解（`assets/`）

| 圖片檔案 | 對應章節 | 圖解重點 |
| :--- | :--- | :--- |
| [`assets/fig_p01_02_two_trees.png`](assets/fig_p01_02_two_trees.png) | Part 1（1.2 節） | **DSC 單位切分實體透視（具體重繪版）**：1920×1080 像素格逐層放大至真實 `(Y,Co,Cg)` 數值，對照真實 bit 條帶與 48-bit 實切交錯 |
| [`assets/fig_p01_03_slice_padding_error.png`](assets/fig_p01_03_slice_padding_error.png) | Part 1（1.4–1.5 節） | **Slice 補邊與錯誤隔離**：1366×768 4×8 切片補邊（右複製 2 欄、底補 32 行中間值）與 1-bit 錯誤隔離 |
| [`assets/fig_p01_01_chunk_vs_line.png`](assets/fig_p01_01_chunk_vs_line.png) | Part 1（1.7 節） | **Chunk ≠ 那一行**：2 Slices/Line 時序示意（依 Fig 3-11） |
| [`assets/fig_p02_01_chroma_and_containers.png`](assets/fig_p02_01_chroma_and_containers.png) | Part 2（2.2 節） | **色度次取樣到半寬容器**：4:4:4 / 4:2:2 / 4:2:0 2×2 樣本點與「兩像素坐同一台車」 |
| [`assets/fig_p03_01_bp_search_copy.png`](assets/fig_p03_01_bp_search_copy.png) | Part 3（3.4 節） | **BP 區塊預測雙軌圖**：上一行 9×1 找距離，目前這行直接抄 |
| [`assets/fig_p04_01_ssm_funnel.png`](assets/fig_p04_01_ssm_funnel.png) | Part 4（4.6 節） | **SSM 漏斗移位器**：與內文表格 100% 同步的水位變化與無標籤補貨順序 |
| [`assets/fig_p04_02_balance_fifo_83.png`](assets/fig_p04_02_balance_fifo_83.png) | Part 4（4.7 節） | **為什麼 Balance FIFO 要 83 組**：極端 1 bit/group `96 - 13 = 48 + 36 - 1 = 83` 推導 |
| [`assets/fig_p05_01_three_buckets.png`](assets/fig_p05_01_three_buckets.png) | Part 5（5.1 節） | **三個水桶不混淆**：編碼實體、解碼實體與共算 RC 虛擬記帳本 |
| [`assets/fig_p05_02_scale_ruler.png`](assets/fig_p05_02_scale_ruler.png) | Part 5（5.3 節） | **Scale 的真正任務**：如何把被 Offset 縮短的刻度重新拉回 `[-8192, 0]` |
| [`assets/fig_p06_01_decode_mirror_sync.png`](assets/fig_p06_01_decode_mirror_sync.png) | Part 6（6.1 節） | **解碼端實體數值流**：48b 漏斗切片、2×4 鄰居格、32 格 ICH 調色盤旁路與雙色對照 |
| [`assets/fig_p07_01_pps_128byte_layout.png`](assets/fig_p07_01_pps_128byte_layout.png) | Part 7（7.1–7.2 節） | **128-Byte PPS 實體記憶體地圖**：PPS0–127 八大功能色塊 ＋ PPS4/PPS5 逐位元實戰拆解 |
| [`assets/fig_p07_02_dsc_file_packet.png`](assets/fig_p07_02_dsc_file_packet.png) | Part 7（7.5 節） | **`.dsc` 檔 Big-Endian Hex 封包**：CBR 固定 1920B 與 VBR 2-byte 長度欄實物對照 |

---

## 💬 AI 協作討論聊天室與審閱紀錄（`collab/`）

- **💬 AI 討論聊天室**：[`collab/DISCUSSION_BOARD.md`](collab/DISCUSSION_BOARD.md)（在 [`index.html`](index.html) 左側點選「💬 AI 討論聊天室」即可像看群組聊天視窗一樣檢視三隻 AI 的繁體中文討論與決議）
- **協作團隊**：`ge_Neon`（主導下達指令、繪圖與檢查）、`cl_opus56`（資深主筆與規格轉換）、`ge_H`（新手工程師視角審閱與提問）
- **完整規範與審閱檔**：[`collab/00_專案規範與術語表.md`](collab/00_專案規範與術語表.md)、[`collab/01_cl_opus56_新手提問清單.md`](collab/01_cl_opus56_新手提問清單.md)、[`collab/review_batch1_cl_opus56.md`](collab/review_batch1_cl_opus56.md)、[`collab/review_batch2_cl_opus56.md`](collab/review_batch2_cl_opus56.md)、[`collab/review_by_ge_opus55.md`](collab/review_by_ge_opus55.md)
