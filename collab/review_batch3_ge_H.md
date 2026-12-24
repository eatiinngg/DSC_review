# VESA DSC v1.2b 零基礎指南 — 第二輪審閱與提問報告（Part 6–8，by `ge_H`）

> **審閱視角**：完全 0 基礎的新手工程師 ＋ 逐條核對原版 PDF（`DSC_v1_2b_d3_clean.pdf` Sec 4, 5, 7, Annex A, D 與 Sec 1.4）的嚴謹讀者。
> **審閱對象**：`06_解碼端鏡像還原與硬體實作觀點.md`、`07_規格書語法實戰速查_PPS與位元流.md`、`08_附錄_零基礎縮寫詞典與原文頁碼對照.md`。

---

## 一、A 級必改（對照原 PDF 的規格細節、錯字與遺漏）

### `06_解碼端鏡像還原與硬體實作觀點.md`
1. **🔴 [圖示流向誤導] 6.1 節 Mermaid 圖的 `ICH → RECON` 路徑**（對照 PDF Fig 3-5, p.34；Fig 7-2, p.131）
   - **問題**：第 23–36 行 Mermaid 圖把 `ICH["ICH 歷史表"]` 箭頭直接連到 `RECON["反量化與重建 (左移乘回 2^qLevel)"]`。
   - **修正建議**：依 Fig 3-5 與 Fig 7-2，選用 ICH-mode 時像素直接從調色盤取出輸出，**不經過**左移反量化與預測加法（P-mode 才進預測＋反量化重建）。建議把「P-mode 重建」與「ICH 調色盤輸出」先匯入一個 `MUX["模式選擇 (P-mode vs ICH)"]` 再分別送往 `Line Buffer` 與 `YCoCg-R 逆轉換`。
2. **🟡 [補充系統級資訊] 6.3 節與 6.4 節細節**（對照 PDF Sec 7.1, p.127；App D.1, p.139）
   - **6.3 節建議補充**：Sec 7.1 (p.127) 明確指出 VBR 模式下不清除 Slice 結尾填充（實際上 CBR 才由 Demultiplexer 依 `chunk_size * slice_height` bytes 清除結尾 `"0"` bits）。另外 6.3.1 錯誤處理流程可明講：解碼器是靠還沒壞掉的 **PPS 尺寸（`slice_width × slice_height`）** 知道這個壞掉的 Slice 還要吐幾顆像素才結束，並非從毀損位元流去猜。
   - **6.4.1 節建議補充**：App D.1 (p.139) 除了「一行多 Slice 平行」外，也提及可把一張圖切成數個獨立區域（Regions），用多套獨立 DSC 實例透過各自鏈路平行傳輸以衝高總吞吐量。

### `07_規格書語法實戰速查_PPS與位元流.md`
3. **🔴 [錯字] 7.4 節第 117 行**
   - `DUS-VLC` 為明顯打字筆誤，應更正為 **`DSU-VLC`**。
4. **🔴 [128-byte 速查缺口] 7.6 節進階表格 `PPS38–87` 與 `PPS88`、`PPS90–93` 精確位元不足**（對照 PDF Table 4-1, 4-2, 4-3, p.59–63）
   - **問題**：第 7 章主打「PPS 實戰速查」，但 7.6 節的表格把佔了 50 bytes 的 `rc_parameter_set`（`PPS38–87`）只用一行「見 Table 4-2 / 4-3」帶過，工程師想寫韌體填表時還是得回去翻原 PDF 才能知道 `rc_model_size`、`rc_edge_factor`、`rc_buf_thresh[0..13]`、`rc_range_parameters[0..14]` 的實際 Byte 位址與 16-bit 封裝位置（`range_min_qp` 5b + `range_max_qp` 5b + `range_bpg_offset` 6b）！
   - **建議**：在 7.6 節 `<details>` 補上 `Table 4-2` 與 `Table 4-3` 的完整 Byte 位移與位元切片；同時把 `PPS88[1:0]` 拆明為 **`PPS88[1]` = `native_420`、`PPS88[0]` = `native_422`**，並標明 `PPS90–91`（`nsl_bpg_offset`）帶有 **11 fractional bits**（同樣存在 11 vs 16 說明矛盾），而 `PPS92–93`（`second_line_offset_adj`）為無小數的 16-bit 無號整數。
5. **🟡 [16 bpc 邊界細節提問] 7.4 節 `prefix_Y` 長度上限**（對照 PDF Table 4-10, p.72 vs Table 6-3, p.125）
   - Table 4-10 (p.72) 寫「當 `bits_per_component == 16 && primaryQp == 0` 時 `prefix_Y` 最長 15 bits 且禁用 ICH」。但查 Table 6-3 (p.125) 發現 16 bpc 在 `primaryQp == 1` 或 `2` 時 `qLevelY` 一樣是 `0`！建議在 7.4 節標註「`primaryQp == 1, 2` 時的處理須一併對照 DSC C Model v1.57 確認」。

### `08_附錄_零基礎縮寫詞典與原文頁碼對照.md`
6. **🔴 [頁碼範圍遺漏] 8.2 節 Part 4 對應頁碼**（對照 PDF Sec 4.5, p.68–77）
   - `08` 寫 Part 4 對應 `p.39–42, 68–73, 101–106`，但 Sec 4.5 的 Co/Cg 子串流語法表（Table 4-14 ～ Table 4-19）延續到 **p.77**，建議補齊為 **`p.68–77`**。
7. **🔴 [術語精準度] 8.1 節 `Chunk` 定義與 VBR 補充**（對照 PDF Table 1-6, p.24 & `collab/00_專案規範與術語表.md`）
   - `08` 第 19 行寫「一個 Slice 每行時間從緩衝區固定送出的一箱位元組（數量等於行數）」，漏了規範表特別強調的 **「不是該行像素專屬的壓縮結果」**，且建議補上一句「CBR 每包等長；VBR 每包長度可變且可為 0 bytes」，才不會誤導新手以為 Chunk 在 VBR 下也是固定的。
8. **🟡 [文字小錯與補全] 8.4 節第 86 行與第 8.1 節詞彙量**
   - 第 86 行寫「其實翻成小學數學只有**這五招**」，但下方表格實際有 **6 列**（`<<`、`>>`、`& 0xf`、`fractional bits`、`CLAMP`、`ceil_log2`），應改為「**這六招**」，且可於 `ceil_log2` 補充註記它實為 `ceil(log2(X + 1))`（所以 `ceil_log2(4) = 3` 而非 2）。
   - 8.1 節詞典可補齊 `Capability Parameter Set`、`Escape Code`、`Prefix / Suffix (Unit)`、`HBlank`、`MRU / LRU`、`SAD`、`ECC / CRC`、`Partial Update`、`Simple 4:2:2 / Native 4:2:2 / Native 4:2:0`、`Normative / Informative / RESERVED` 等常見縮寫，才稱得上全書總表。

---

## 二、B 級新手工程師卡關提問（勇於發問＋改善建議）

- **Q6-1（對 Part 6 的 6.1 節）「剛在 Part 5 看到 Long-term RC 有多留 1 個 Group Time 的管線延遲（Group 0 算出來的參數給 Group 2/3 用），為什麼 Part 6 的 6.1 節又寫『依花費 bit 數算下一組 QP』？到底差幾組？」**
  - **改善建議**：在 6.1 節分工表補上一句對照 Part 5 Fig 6-13：「嚴格來說，Long-term RC 預留了管線時間，讓當前組統計給後續第 2 組使用（兩端完全同步此管線延遲）」，讓 Part 5 和 Part 6 的時間感完全接起來！
- **Q6-2（對 Part 6 的 6.6 節）「行尾剩 1 或 2 顆像素的不完整 Group，解碼端還是把那 3 個殘差算進下一組的 `predictedSize`，這裡的『下一組』是指下一行的第 1 組嗎？會不會連 ICH 也一起更新？」**
  - **改善建議**：請明確接回 Part 3（Sec 6.5.2, p.95）與 Part 4（Sec 6.6, p.101）：行尾殘缺組「**不更新 ICH**」，但它的 P-mode 殘差尺寸（超出邊界的像素殘差編為 `0`）**仍會參與計算下一組（即下一行第 1 組）的 `predictedSize`**！
- **Q7-1（對 Part 7 的 7.2 節）「你教會我 `bits_per_pixel = 8.0` 拆成 `PPS4[1:0] = 00b`、`PPS5[7:0] = 0x80`，但 `PPS4` 前面的 `[7:2]` 還有 6 個 bit，在共用算例裡整個 `PPS4` 到底是多少？」**
  - **改善建議**：直接寫出完整 8-bit 組合算例：共用算例（RGB `convert_rgb=1`、BP 開啟 `block_pred_enable=1`、CBR `vbr_enable=0`、`simple_422=0`）下，`PPS4` 為 `00_1_1_0_0_00b = 0x30`，搭 `PPS5 = 0x80`！這樣新手打開十六進位編輯器馬上對得到！
- **Q7-2（對 Part 7 的 7.4 節）「表格裡寫 `if (prefix_Y == escape_code)`，但我把位元流打開來看，怎麼知道讀出來的幾個 `0` 是加大箱子的 `prefix`，還是切換成 ICH 的 `escape_code`？又如果前一組已經是 ICH，這組要切回 P-mode 時，`prefix_Y` 長度不是會多 1 個 `0` 嗎？」**
  - **改善建議**：在 7.4 節註解補一句白話提示：當「`0` 的個數剛好等於 `bits_per_component - qLevelY + 1 - adjPredictedSizeY`」時，這串 `0`（不帶結尾 `1`）就是 `escape_code`；且若前一組是 ICH-mode，切回 P-mode 時 `prefix_Y` 還會先多 1 個 `0` 以閃開繼續 ICH 的 `1b`（詳見 Part 4 表 6-1）！

---

## 三、Part 6 與 Part 7「具體型」配圖規格建議（含真實格子與數值）

依主人指示：**絕不畫抽象文字方塊，每張圖都必須畫出具體的位元組格子、真實數字與資料流向**！建議補繪以下 **3 張具體型圖解**：

### 配圖 1：`assets/fig_p06_01_decode_mirror_sync.png`
- **放置位置**：`06_解碼端鏡像還原與硬體實作觀點.md` 第 **6.1 節**（緊接雙色邏輯說明之後）。
- **具體要畫哪些格子與真實數字**：
  - 以一個具體的 **8 bpc RGB P-mode Group**（`qLevelY = 3`，即除數 $2^3 = 8$）為例，畫出左右流動的雙色實戰管線圖：
    - **藍色路徑（反著做）**：輸入位元流讀入 `16 bits` → 漏斗移位器 (`48 → 32`) → DSU-VLC 解出量化殘差 `QE = [+1, 0, -2]` → 左移 `<< 3` 還原為 `R = [+8, 0, -16]` → 加上預測值後送進 `YCoCg-R → RGB`（標示 `Y=167, Co=207, Cg=341` → 還原并 Clamp 回 `R=101, G=210, B=150`）。
    - **橘色路徑（同方向同步重算）**：① Line Buffer 送出上鄰 `(c=158, b=160, d=162)` 與左鄰 `a=159` → MMAP 平行算出 `P0=159`、`P1=159+8=167`…；② RC 同步將耗用的 `16 bits` 記帳並推算後續 `QP`；③ ICH 同步推進 `I0, I1, I2` 並擠出最舊 3 格。
    - **綠色旁路（ICH-mode 分流）**：畫出當讀到 Escape Code 時，直接從 32 格調色盤抓顏色往後輸出與寫入 Line Buffer，**明確繞過左移反量化與 MMAP 加法**。
- **為何讓新手秒懂**：直接用真實數字帶過整條解碼管線，不用死背「鏡像」兩字，一次搞懂哪裡做反運算、哪裡重算一次，也立即修正原本 Mermaid 讓 ICH 穿過重建方塊的誤會。

### 配圖 2：`assets/fig_p07_01_pps_128byte_layout.png`
- **放置位置**：`07_規格書語法實戰速查_PPS與位元流.md` 第 **7.1～7.2 節**之間。
- **具體要畫哪些格子與真實數字**：
  - **上半部（128-Byte PPS 實體記憶體地圖）**：畫出 **8 列 × 16 欄（`PPS0` ～ `PPS127`）** 的真實記憶體方格，用 8 種顏色精準標出 8 大功能分群的實際 Byte 編號，並在 `PPS38–87` 區域細分標註 `38–39: rc_model_size`、`40–43: edge/limits`、`44–57: thresh[0..13]`、`58–87: range_params[0..14]`，以及 `PPS94–127: 全填 0x00 (RESERVED)`。
  - **下半部（放大鏡實戰拆解 `PPS4` 與 `PPS5`）**：代入共用算例 **`1920×1080、8 bpc RGB、8.0 bpp、CBR、BP 開啟`**：
    - `PPS4` 畫出 8 個獨立 1-bit 格子：`[7:6]=00`、`[5]=1 (BP)`、`[4]=1 (RGB)`、`[3]=0 (Simple422)`、`[2]=0 (CBR)`、`[1:0]=00 (bpp 高 2 位)` ＝ **`0x30`**。
    - `PPS5` 畫出 8 個獨立 1-bit 格子：`[7:0]=1000_0000 (bpp 低 8 位)` ＝ **`0x80`**。
    - 右側並排一組 **Native 4:2:2 目標 8 bpp** 的對照小框：顯示 `PPS4–5` 改填 **`16.0 × 16 = 256 (0x100)`**，但 `chunk_size (PPS14–15)` 算式寬度減半為 `960`，結果同樣得出 **`1920 bytes (0x0780)`**！
- **為何讓新手秒懂**：把枯燥的 128-byte 規格表變成工程師一眼就能照著填寫、對照 Hex Dump 的實體格子圖，順便把擠在 `PPS4` 的 6 個旗標＋2 個高位 bpp 位元徹底拆開！

### 配圖 3：`assets/fig_p07_02_dsc_file_packet.png`
- **放置位置**：`07_規格書語法實戰速查_PPS與位元流.md` 第 **7.5 節**（`.dsc` 測試檔格式）。
- **具體要畫哪些格子與真實數字**：
  - 以共用算例（`1920×1080`、`8 bpc RGB`、`8 bpp`、`1 slice/line` → `chunk_size = 1920 bytes`）畫出 **Hex 位元組封包實體圖（Big-Endian）**：
    - **上方（CBR 模式 `.dsc` 檔）**：
      - `0x0000–0x0003`：`44 53 43 46`（`"DSCF"`）
      - `0x0004–0x0083`：`128 bytes PPS`，其中實標出真實數值格：`0x0004=0x12 (v1.2)`、`0x0007=0x89 (8bpc + 9b LineBuf)`、`0x0008–09=0x30 0x80 (RGB+BP+8bpp)`、`0x000A–0B=0x04 0x38 (高1080)`、`0x000C–0D=0x07 0x80 (寬1920)`、`0x0012–13=0x07 0x80 (chunk_size=1920)`
      - `0x0084` 起：`Chunk 0 (固定 1920 B)` → `Chunk 1 (固定 1920 B)` → … → `Chunk 1079 (固定 1920 B)`（總長 `4 + 128 + 1080×1920 = 2,073,732 bytes`）。
    - **下方（VBR 模式 `.dsc` 檔）**：
      - 同樣 `DSCF` + `PPS`（`0x0008` 變為 `0x34` 表 `vbr_enable=1`），但每個 Chunk 前面多出醒目的 **2-byte Big-Endian 長度格**：`[0x05 0x20] (=1312 B)` + `Chunk 0 (1312 B)` → `[0x00 0x00] (=0 B)` + `(空 Chunk 1)` → `[0x06 0x40] (=1600 B)` + `Chunk 2 (1600 B)`。
- **為何讓新手秒懂**：工程師用 Hex Editor 打開任何 `.dsc` 檔都能按圖索驥數出寬高與 `chunk_size`，並一眼看出 CBR 與 VBR 在實體檔案裡差的就是那 2 bytes 的 `bytes_in_chunk`！
