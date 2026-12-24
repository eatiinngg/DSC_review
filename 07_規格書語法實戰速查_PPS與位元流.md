[← 上一章：Part 6 解碼端鏡像還原與硬體實作觀點](06_解碼端鏡像還原與硬體實作觀點.md) ｜ [🏠 回主目錄](README.md) ｜ [下一章：Part 8 附錄：縮寫詞典與原文頁碼對照 →](08_附錄_零基礎縮寫詞典與原文頁碼對照.md)

# Part 7：規格書語法實戰速查 — 128-byte PPS 與位元流解析

> 💡 **一句話看懂本章**：整本規格書第 4、5 章都在講「雙方講好的暗號格式」——螢幕端先用 **Capability Parameter Set** 報上「我會什麼」，來源端再填好一份 **128-byte PPS 說明書**連同壓縮資料送出；你不用背 byte 順序，只要按「8 大功能分群」查表就能精準填對每一個欄位！

📌 **本章對應原 PDF**：Section 4（Syntax）、Section 5（Capability Parameter Set）、Annex A（.DSC File Format），頁碼 **p.55–78, p.134**。

🎯 **本章學習目標**：
1. 把原本按 byte 順序排列、令人眼花撩亂的 **128-byte PPS**，按 **8 大功能分群**一眼看懂，並區分「使用者決定 / 硬性公式 / 抄建議值」。
2. 學會看懂 `PPS4[1:0], PPS5[7:0]` 這種跨位元組拼法，並親手算一次 `8 bpp` 與 `Native 4:2:2` 的兩倍抵銷。
3. 掌握 **`rc_parameter_set`（50 bytes）** 四大經典查表陷阱，避開實作地雷。
4. 用白話逐行看懂 `Y_syntax_element()` 語法表（分出「閱讀控制條件」vs「真的佔 bit 數的資料」）。
5. 透過時序圖分清楚 **Capability Parameter Set** 與 **PPS** 的溝通方向，以及測試檔 **`.dsc`** 的檔案格式。

---

## 7.1 128-byte PPS 依「功能分群」白話拆解（原 PDF Table 4-1, p.55–61）

原 PDF 的 Table 4-1 按照 `PPS0` 到 `PPS127` 的記憶體順序排，把相關參數拆得七零八落。實戰上，把這 128 bytes 分成 **8 大功能群組**，馬上就知道每個欄位是「你決定」、「硬性公式必算（算錯必壞）」，還是「可調／直接抄 Annex E 建議值」：

| 功能分群 | 關鍵欄位（Byte 範圍） | 白話意義 | 填寫來源與強制性 |
| :--- | :--- | :--- | :--- |
| **1. 版本與格式** | `dsc_version_major/minor` (PPS0)、`pps_identifier` (PPS1)、`bits_per_component` (PPS3[7:4])、`linebuf_depth` (PPS3[3:0])、`convert_rgb` (PPS4[4])、`simple_422` (PPS4[3]) | 決定跑 v1.1 (`0x1`) 或 v1.2+ (`0x2`)、色深 (8/10/12/14/16 bpc)、Line Buffer 能力、RGB 或 YCbCr | **使用者／系統能力決定**（硬性規範） |
| **2. 畫面與切片尺寸** | `pic_height/width` (PPS6–9)、`slice_height/width` (PPS10–13)、`block_pred_enable` (PPS4[5]) | 畫面長寬與單一 Slice 長寬；是否啟用 BP 區塊預測 | **使用者決定**（4:2:x 下 `slice_width` 須偶數、4:2:0 `slice_height` 須偶數） |
| **3. 碼率與延遲** | `vbr_enable` (PPS4[2])、`bits_per_pixel` (PPS4–5)、`chunk_size` (PPS14–15)、`initial_xmit_delay` (PPS16–17)、`initial_dec_delay` (PPS18–19) | CBR/VBR、目標 bpp（4 fractional bits）、每行 Chunk 長度、收發端初始等待時間 | `bits_per_pixel` **你決定**；`chunk_size` 與 `initial_dec_delay` **硬性公式 (`shall`)**；`xmit_delay` **抄建議值/可調** |
| **4. RC 線性轉換** | `initial_scale_value` (PPS21)、`scale_increment_interval` (PPS22–23)、`scale_decrement_interval` (PPS24–25)、`first_line_bpg_offset` (PPS27)、`nfl_bpg_offset` (PPS28–29)、`slice_bpg_offset` (PPS30–31)、`initial_offset` (PPS32–33)、`final_offset` (PPS34–35) | 控制水位虛擬線性映射、首行額外預算與切片結尾收斂 | `nfl_bpg_offset`、`slice_bpg_offset`、`final_offset` **硬性公式 (`shall`)**；其餘 **抄建議值／依公式** |
| **5. 平坦度門檻** | `flatness_min_qp` (PPS36)、`flatness_max_qp` (PPS37) | 允許啟動 Flatness 偵測與急降 QP 的 QP 上下限 | **抄建議值 (Table E-5)**（可調） |
| **6. RC 門檻與 Range** | `rc_parameter_set` (PPS38–87，共 **50 bytes**) | 含 `rc_model_size`、`rc_edge_factor`、14 個水位門檻與 15 組 `min/max QP + bpg_offset` | **抄建議值 (Table E-4, E-5)**（可調） |
| **7. Native 4:2:x 專用** | `native_420` / `native_422` (PPS88)、`second_line_bpg_offset` (PPS89)、`nsl_bpg_offset` (PPS90–91)、`second_line_offset_adj` (PPS92–93) | 啟用原生半寬容器格式，以及為 4:2:0 第 2 行 Cr 補償預算 | `native_422/420` **你決定**；`nsl_bpg_offset` **硬性公式 (`shall`)**；其他 **抄建議值** |
| **8. 保留欄位** | `RESERVED`（PPS2, PPS4[7:6], PPS16[7:2], PPS94–127 等） | 保留供未來版本擴充使用 | **硬性填 `0`**（解碼端忽略） |

> ⚠️ **必知地雷：`scale_increment_interval` 溢位問題（Table E-2 & E-3, p.143）**
> 因為 `scale_increment_interval` 只有 **16 bits（最大值 65,535）**，如果 `slice_height` 切太高（例如 `2048×4096`），算出來的 interval 會超過 65,535 導致無法填入 PPS！此時必須依照 Table E-3 **把 `slice_height` 切小一點**（例如改為 `2048×2048`）。

![圖 7-1：128-Byte PPS 實體記憶體地圖與 PPS4/PPS5 位元拆解](assets/fig_p07_01_pps_128byte_layout.png)

**看圖重點**：
1. 上半部每一格就是 1 byte，格內第一行是 PPS 編號，第二行是欄位簡稱。顏色對應上表的 8 大分群。
2. `PPS4` 同時裝了好幾群的欄位，圖上只能塗一種顏色，實際內容請看左下角的逐 bit 拆解。
3. 左下角的 `PPS4`、`PPS5` 怎麼算出來，下一節會一步一步示範。

---

## 7.2 跨 Byte 拼接與 Native 兩倍 bpp 實算（原 PDF Sec 4.1.1, p.55, 57–58）

### 1. 看懂 `PPS4[1:0], PPS5[7:0]` 這種寫法（Sec 4.1.1, p.55）
規格書規定：跨多個位元組的欄位，**先列出的 PPS Byte 放高位元（MSB）**，後列出的放低位元（LSB）。

以全書共用算例 **`bits_per_pixel = 8.0`** 為例（此欄位有 **4 個 fractional bits**，最小單位為 `1/16`）：
1. 換算存入整數：$8.0 \times 16 = \mathbf{128}$。
2. 轉成 10-bit 十六進位／二進位：`128 = 0x080 = 00_1000_0000b`。
3. 切進對應欄位：
   - 最高 2 bits 放入 **`PPS4[1:0]`** ＝ `00b`
   - 低 8 bits 放入 **`PPS5[7:0]`** ＝ `1000_0000b` ＝ **`0x80`**！

**那整個 `PPS4` 是多少？** `bits_per_pixel` 只占 `PPS4` 的最低 2 bits，其餘 6 bits 是別的欄位。以共用算例（RGB 輸入、CBR）並**開啟 BP** 為例：

| `PPS4` 的 bit | 欄位 | 值 | 原因 |
| :--- | :--- | :--- | :--- |
| `[7:6]` | `RESERVED` | `00` | 保留位元填 `0` |
| `[5]` | `block_pred_enable` | `1` | 開啟 BP |
| `[4]` | `convert_rgb` | `1` | RGB 輸入，要轉 YCoCg-R |
| `[3]` | `simple_422` | `0` | 不是 Simple 4:2:2 |
| `[2]` | `vbr_enable` | `0` | CBR |
| `[1:0]` | `bits_per_pixel[9:8]` | `00` | 上面算出的最高 2 bits |

合起來是 `0011_0000b` ＝ **`PPS4 = 0x30`**，下一個 byte 是 **`PPS5 = 0x80`**。用十六進位編輯器打開 PPS，在這個位置就會看到 `30 80`。

### 2. 實算一次：為什麼 Native 4:2:2 / 4:2:0 的 `bits_per_pixel` 要寫兩倍？（p.57–58）
假設你一樣想用 **1920 寬** 的圖片，以實際碼率 **8 bpp** 壓縮 **Native 4:2:2** 影片：
- 在 Native 4:2:2 下，PPS 的 `bits_per_pixel` 必須寫成目標實際 bpp 的 **兩倍**：$8.0 \times 2 = \mathbf{16.0}$（存入值 $16.0 \times 16 = \mathbf{256} = \text{0x100}$）。
- 但同時計算 `chunk_size` 時，公式用的寬度減半（`(slice_width >> 1)`）：
  $$\text{chunk\_size} = \left\lceil \frac{16.0 \times (1920 \gg 1)}{8} \right\rceil = \left\lceil \frac{16.0 \times 960}{8} \right\rceil = \mathbf{1,920\text{ bytes}}$$
- 你看！**「bpp 乘 2」和「寬度除以 2」剛好完美抵銷**，整條掃描線總傳輸量依然是紮紮實實的 `1,920 bytes`（相當於每顆實際像素 8 bits）！
- 對應的欄位值：`0x100` 拆成 `PPS4[1:0] = 01b`、`PPS5 = 0x00`，並設 `PPS88[0]`（`native_422`）＝ `1`。

---

## 7.3 `rc_parameter_set`（50 Bytes）四大查表避坑指南（原 PDF Table 4-2/4-3, p.62–63；App E, p.143–145）

這 50 bytes（PPS38–87）大部分可以直接從 **Table E-4** 與 **Table E-5** 抄預設建議值，但實際填進暫存器時有 **四個超級經典地雷**：

1. **`rc_buf_thresh[0..13]` 必須右移 6 位（省略低 6 個 `0`）**：
   Table E-4 寫第一個門檻是 `896`，但 PPS 每個門檻只有 **8 bits**（裝不下 896）！規格書會自動在低位補 6 個 `0`（即乘以 64），所以你填進 PPS44 的數字是 **`896 >> 6 = 14`（`0x0E`）**！
2. **`rc_edge_factor` 自帶 1 個小數位**：
   Table E-4 寫 `6 (or 3.0)`，代表存在 4-bit 欄位裡的值是 **`6`**（因為帶 1 個 fractional bit，實質倍率為 $6 / 2 = 3.0$）。
3. **`range_bpg_offset` 是 6-bit 有號整數（Signed）**：
   Table E-5 裡常出現負數（例如 `-12`），必須用 6-bit 二補數填入（`-12` 為 `110100b = 0x34`）。
4. **兩項特殊與矛盾注意**：
   - 若跑 **DSC v1.1 且輸入為 YCbCr（`dsc_version_minor = 1 && convert_rgb = 0`）**：Table E-2 (p.143) 提醒所有 QP 門檻（`range_min/max_qp`、`flatness_min/max_qp`、`rc_quant_incr_limit0/1`）建議一律 **減 1**。
   - **矛盾標註（須對照 DSC C Model v1.57）**：Table 4-1 (p.59–60) 裡 `nfl_bpg_offset`、`slice_bpg_offset`、`nsl_bpg_offset` 的 Format 欄寫 `Unsigned (11 fractional bits)`（Sec 6.8.2 p.115 亦用 11 fractional bits），但 Definition 文字卻寫 `rounded up to 16 fractional bits`——請依 C Model 與格式欄的 **11 fractional bits** 為準並核對確認。

---

## 7.4 白話逐行讀懂語法表：以 `Y_syntax_element()` 為例（原 PDF Table 4-9, p.71）

規格書第 4 章的語法表長得很像 C 語言程式碼（有 `for`、`if`、`else`），新手常誤以為這些條件句也要佔 bit！其實它是一份 **「位元流閱讀順序說明書」**：**只有右側 `Size (Bits)` 欄有寫位元數的那幾行，才是真正存在位元流裡佔空間的資料**！

我們逐行翻譯 **Table 4-9（`Y_syntax_element()`，p.71）**：

```c
Y_syntax_element() {
  // [不佔位元] 檢查：目前是每 4 組的第 4 組，且 QP 落在平坦度範圍內嗎？
  if (((grpNum % 4) == 3) && (primaryQp >= flatness_min_qp) && (primaryQp <= flatness_max_qp)) {
    next_flatness_flag        // 【真正佔 1 bit！】通知兩組後的超群組平不平坦
  }
  // [不佔位元] 檢查：目前是每 4 組的第 1 組，且前面曾喊過平坦嗎？
  else if (((grpNum % 4) == 0) && next_flatness_flag) {
    if (primaryQp >= somewhatFlatQpThresh) {
      next_flatness_type      // 【真正佔 1 bit！】0=Somewhat flat, 1=Very flat
    }
    next_flatness_group       // 【真正佔 2 bits！】指定 4 組中的哪一組要調降 QP
  }
  prefix_Y                    // 【真正佔 1～15 bits！】DSU-VLC 尺寸前綴或 ICH Escape Code
  if (prefix_Y == escape_code) {
    if (!native_422) {
      ich_index[0]            // 【真正佔 5 bits！】(4:4:4/4:2:0 時放 Y 通道)第 1 顆像素 ICH 索引
    }
  } else {
    quantized_residual_Y[0]   // 【真正佔 MAX(resSize, predSize) bits】第 1 顆像素 Y 殘差
    quantized_residual_Y[1]   // 【真正佔同寬度 bits】第 2 顆像素 Y 殘差
    quantized_residual_Y[2]   // 【真正佔同寬度 bits】第 3 顆像素 Y 殘差
  }
}
```

### 看到一串 `0`，怎麼分辨是「加大尺寸」還是「切到 ICH」？（原 PDF Table 6-1, p.103）
要先看**前一組**是什麼模式，因為同樣的位元在兩種情況下意思不同。

**前一組是 P-mode**：先算出 Escape Code 的長度 `N = bits_per_component - qLevelY + 1 - adjPredictedSizeY`，再邊讀邊數 `0`：
- 還沒數到 `N` 個就遇到 `1` → 這組是 **P-mode**，`0` 的個數就是尺寸要加大多少。
- 連續數到 `N` 個 `0` → 這就是 **Escape Code**，這組是 **ICH-mode**。後面**沒有**結尾的 `1`，下一個 bit 已經是別的資料。

例如 8 bpc、`qLevelY = 2`、`adjPredictedSizeY = 3`，`N = 8 - 2 + 1 - 3 = 4`：

| 讀到的位元 | 意思 |
| :--- | :--- |
| `1` | P-mode，尺寸不變（3 bits） |
| `01` | P-mode，加大 1（4 bits） |
| `0001` | P-mode，加大 3（6 bits ＝ `8 - 2`，也就是 MPP） |
| `0000` | **Escape Code，切到 ICH-mode** |

**前一組是 ICH-mode**：最短的 `1` 被拿來表示「**繼續用 ICH**」。所以要切回 P-mode 時，前面得**多放 1 個 `0`**：
- `1` → 繼續 ICH-mode
- `01` → 切回 P-mode，尺寸不變
- `001` → 切回 P-mode，加大 1
- 加大到最大尺寸（MPP）時，結尾的 `1` 會省略，因為解碼端推得出來。

完整的切換表見 [Part 4](04_位元流打包工廠_熵編碼與子串流多工.md) 4.4 節。

> ⚠️ **16 bpc 的邊界情況（需對照 DSC C Model v1.57 確認）**
> - Table 4-10（p.72）只替 `primaryQp == 0` 訂了特例：`prefix_Y` 最長 15 bits、禁用 ICH。
> - 但 Table 6-3（p.125）裡，16 bpc 在 `primaryQp == 1` 和 `2` 時，`qLevelY` 同樣是 `0`。套用一般公式，Escape Code 是 `17 - adjPredictedSizeY` 個 `0`；當 `adjPredictedSizeY` 為 `0` 或 `1` 時，會超過 Table 4-9 標示的 15 bits 上限。
> - 規格沒有說明這時怎麼處理，**實作前需對照 DSC C Model v1.57 確認**，不要自行套用 `primaryQp == 0` 的特例。

---

## 7.5 雙向握手：Capability Parameter Set vs PPS，與 `.dsc` 測試檔（原 PDF Sec 4.1.2, Sec 5, App A, p.63, 78, 134）

新手常分不清 Sec 5 的 **能力參數集（Capability Parameter Set）** 和 Sec 4 的 **PPS**。其實兩人方向剛好相反——先由螢幕端告訴主機「我接得住什麼」，再由主機決定「這次就這樣壓」：

```mermaid
sequenceDiagram
    participant SRC as 來源端 (編碼器 / 顯示卡)
    participant SNK as 接收端 (解碼器 / 螢幕面板)

    Note over SRC,SNK: 步驟 1：螢幕報上自己的硬體能力 (Sec 5, Table 5-1, Informative)
    SNK->>SRC: Capability Parameter Set<br/>(支援版本、Display_bpc、Line_buf_bit_depth、BP支援、Native 4:2:2/4:2:0、Vbr_allowed、Rate_buffer_size)
    Note over SRC: 步驟 2：來源端依能力決定參數並填滿 128-byte PPS
    SRC->>SNK: 可靠傳送 128-byte PPS (建議加 ECC，必須在首筆像素前抵達！)
    SRC->>SNK: 開始傳送 DSC 位元流 (Picture / Slice / Chunks)
```

### 官方參考測試檔 `.dsc` 格式長什麼樣？（Annex A, Table A-1, p.134）
做晶片驗證或跑 C Model 時，常會看到副檔名為 `.dsc` 的二進位檔案，它只裝 **單一張壓縮畫面**，所有欄位皆為 **Big-Endian（大端序）**，結構超級乾淨：

```text
+-------------------+--------------------+----------------------------------------------+
| "DSCF" (4 bytes)  |  PPS (128 bytes)   |  [僅 VBR 時每包前加 2-byte bytes_in_chunk]   |
|  ASCII 檔頭辨識   |  完整 PPS0~PPS127  |  Chunk 0 -> Chunk 1 -> Chunk 2 -> ...        |
+-------------------+--------------------+----------------------------------------------+
```

![圖 7-2：.dsc 檔案 Big-Endian Hex 實體封包結構（CBR vs VBR）](assets/fig_p07_02_dsc_file_packet.png)

**看圖重點**：
1. 檔頭 `44 53 43 46` 是 `"DSCF"` 四個字母的 ASCII 碼。
2. 檔頭占 4 bytes，所以 **檔案位址 ＝ PPS 編號 ＋ 4**。例如 `PPS4` 在檔案的 `0x0008`。圖中只挑重點 byte 畫出，沒畫到的 PPS byte 仍然存在。
3. **CBR**：每個 Chunk 一樣長，1 個 Slice/行時可直接用 `0x0084 + n × chunk_size` 找到第 `n` 個 Chunk。
4. **VBR**：每個 Chunk 前面多 2 bytes 的長度 `bytes_in_chunk`，要讀完長度才知道下一個 Chunk 在哪裡。長度可以是 `0`。圖中的 1312、0、1600 bytes 是示意數字。

---

## 7.6 進階規格對照折疊區

<details>
<summary>📐 進階規格對照：128-byte PPS Byte-by-Byte 完整索引表（原 PDF Table 4-1, p.55–61）</summary>

| PPS 位址 | 欄位名稱 | 位元數 / 格式 | 備註 |
| :--- | :--- | :--- | :--- |
| `PPS0[7:4]` | `dsc_version_major` | 4b Unsigned | `0x1` |
| `PPS0[3:0]` | `dsc_version_minor` | 4b Unsigned | `0x1` (v1.1) 或 `0x2` (v1.2/1.2a/1.2b) |
| `PPS1[7:0]` | `pps_identifier` | 8b Unsigned | 預設 `0x00` |
| `PPS2[7:0]` | `RESERVED` | 8b | 填 `0` |
| `PPS3[7:4]` | `bits_per_component` | 4b Unsigned | `0x8`=8, `0xA`=10, `0xC`=12, `0xE`=14 (`0x2`專用), `0x0`=16 (`0x2`專用) |
| `PPS3[3:0]` | `linebuf_depth` | 4b Unsigned | `0x8`~`0xD`=8~13 bits；`0xE`/`0xF`/`0x0`=14/15/16 bits (`0x2`專用) |
| `PPS4[7:6]` | `RESERVED` | 2b | 填 `0` |
| `PPS4[5]` | `block_pred_enable` | 1b Flag | `1`=啟用 BP 選擇；`0`=強制只用 MMAP/MPP |
| `PPS4[4]` | `convert_rgb` | 1b Flag | `1`=RGB 轉 YCoCg-R；`0`=YCbCr |
| `PPS4[3]` | `simple_422` | 1b Flag | Native 4:2:2/4:2:0 為 1 時須為 `0` |
| `PPS4[2]` | `vbr_enable` | 1b Flag | `0`=CBR；`1`=VBR |
| `PPS4[1:0], PPS5[7:0]` | `bits_per_pixel` | 10b (4 frac) | `>= 6.0` (max `63.9375`)；Native 4:2:2/4:2:0 須填 **2 倍** |
| `PPS6–7` / `PPS8–9` | `pic_height` / `pic_width` | 各 16b Unsigned | 畫面寬高（像素） |
| `PPS10–11` / `PPS12–13` | `slice_height` / `slice_width` | 各 16b Unsigned | 單一切片尺寸 |
| `PPS14–15` | `chunk_size` | 16b Unsigned | `ceil(bpp * slice_width / 8)`（Native 模式 `slice_width >> 1`） |
| `PPS16[1:0], PPS17` | `initial_xmit_delay` | 10b Unsigned | 編碼初始傳送延遲（`PPS16[7:2]` 填 `0`） |
| `PPS18–19` | `initial_dec_delay` | 16b Unsigned | 解碼初始等待延遲（pixel / container pixel time） |
| `PPS21[5:0]` | `initial_scale_value` | 6b (3 frac) | `PPS20`, `PPS21[7:6]` 填 `0` |
| `PPS22–23` | `scale_increment_interval` | 16b Unsigned | 不得超過 `65535`（否則縮小 `slice_height`） |
| `PPS24[3:0], PPS25` | `scale_decrement_interval` | 12b Unsigned | `PPS24[7:4]` 填 `0` |
| `PPS27[4:0]` | `first_line_bpg_offset` | 5b Unsigned | `PPS26`, `PPS27[7:5]` 填 `0` |
| `PPS28–29` / `PPS30–31` | `nfl_bpg_offset` / `slice_bpg_offset` | 各 16b (11 frac*) | *規格格式與文字 11 vs 16 frac bits 矛盾，須對照 C Model |
| `PPS32–33` / `PPS34–35` | `initial_offset` / `final_offset` | 各 16b Unsigned | `final_offset` 須符合 HRD 強制公式 |
| `PPS36[4:0]` / `PPS37[4:0]` | `flatness_min_qp` / `flatness_max_qp` | 各 5b Unsigned | 高 3 bits 皆填 `0` |
| `PPS38–87` | `rc_parameter_set` | 50 bytes | 逐 byte 位置見下一個折疊區 |
| `PPS88[7:2]` | `RESERVED` | 6b | 填 `0` |
| `PPS88[1]` | `native_420` | 1b Flag | `1`=啟用 Native 4:2:0；僅 v1.2（`0x2`）可用，且 `simple_422`、`native_422` 都須為 `0` |
| `PPS88[0]` | `native_422` | 1b Flag | `1`=啟用 Native 4:2:2；僅 v1.2（`0x2`）可用，且 `simple_422`、`native_420` 都須為 `0` |
| `PPS89[4:0]` | `second_line_bpg_offset` | 5b Unsigned | 僅 `native_420=1` 使用，否則為 `0`；`PPS89[7:5]` 填 `0` |
| `PPS90–91` | `nsl_bpg_offset` | 16b (11 frac*) | 僅 `native_420=1` 使用，否則為 `0`；*同樣有 11 vs 16 frac bits 矛盾，須對照 C Model |
| `PPS92–93` | `second_line_offset_adj` | 16b Unsigned（無小數位） | 僅 `native_420=1` 使用，否則為 `0` |
| `PPS94–127` | `RESERVED` | 272 bits | 全部填 `0` |

</details>

<details>
<summary>📐 進階規格對照：`rc_parameter_set`（PPS38–87）逐 byte 位置與 16-bit 封裝（原 PDF Table 4-2, p.62；Table 4-3, p.63；Table E-4/E-5, p.143–145）</summary>

範例值取自 Table E-4，以及 Table E-5 的「8 bpp / 8 bpc」欄。

| PPS 位址 | 欄位名稱 | 位元數 / 格式 | 範例值 → 填入的 byte |
| :--- | :--- | :--- | :--- |
| `PPS38–39` | `rc_model_size` | 16b Unsigned | `8192` → `0x20 0x00` |
| `PPS40[7:4]` | `RESERVED` | 4b | 填 `0` |
| `PPS40[3:0]` | `rc_edge_factor` | 4b（1 frac） | `3.0` → 存 `6` → `0x06` |
| `PPS41[7:5]` | `RESERVED` | 3b | 填 `0` |
| `PPS41[4:0]` | `rc_quant_incr_limit0` | 5b Unsigned | `11` → `0x0B` |
| `PPS42[7:5]` | `RESERVED` | 3b | 填 `0` |
| `PPS42[4:0]` | `rc_quant_incr_limit1` | 5b Unsigned | `11` → `0x0B` |
| `PPS43[7:4]` | `rc_tgt_offset_hi` | 4b Unsigned | `3`，與下一欄合成 `0x33` |
| `PPS43[3:0]` | `rc_tgt_offset_lo` | 4b Unsigned | `3` |
| `PPS44–57` | `rc_buf_thresh[0..13]` | 14 × 8b | 第 `i` 個在 `PPS(44+i)`，填入「門檻 ÷ 64」，見下方 |
| `PPS58–87` | `rc_range_parameters[0..14]` | 15 × 16b | 第 `i` 組在 `PPS(58+2i)` 與 `PPS(59+2i)`，見下方 |

**`rc_buf_thresh[0..13]` 實際要填的 14 個 byte**：

| 索引 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 門檻 | 896 | 1792 | 2688 | 3584 | 4480 | 5376 | 6272 | 6720 | 7168 | 7616 | 7744 | 7872 | 8000 | 8064 |
| 填入值 | `0x0E` | `0x1C` | `0x2A` | `0x38` | `0x46` | `0x54` | `0x62` | `0x69` | `0x70` | `0x77` | `0x79` | `0x7B` | `0x7D` | `0x7E` |

**每組 `rc_range_parameters` 的 16-bit 封裝**：

| 16-bit 中的位置 | 欄位 | 格式 | 落在哪個 byte |
| :--- | :--- | :--- | :--- |
| `[15:11]` | `range_min_qp` | 5b Unsigned | 第 1 個 byte 的 `[7:3]` |
| `[10:6]` | `range_max_qp` | 5b Unsigned | 第 1 個 byte 的 `[2:0]` ＋ 第 2 個 byte 的 `[7:6]` |
| `[5:0]` | `range_bpg_offset` | 6b Signed（二補數） | 第 2 個 byte 的 `[5:0]` |

- 第 0 組（min=0, max=4, offset=+2）：`00000_00100_000010b` ＝ `0x0102` → `PPS58 = 0x01`、`PPS59 = 0x02`
- 第 14 組（min=12, max=13, offset=−12）：`01100_01101_110100b` ＝ `0x6374` → `PPS86 = 0x63`、`PPS87 = 0x74`

*(Table 4-3 只列出三個欄位的順序與寬度，沒有寫明 bit 編號。上面是依「先列的放高位」推得，實作前需對照 DSC C Model v1.57 確認。)*

⚠️ **`range_max_qp` 的上限**：DSC v1.1 且 `convert_rgb = 0` 時，必須小於 `13 + 2 * (bits_per_component – 8)`（Table 4-3, p.63）。

</details>

---

## 本章重點回顧

1. **8 大分群馴服 PPS**：不用死背 128 byte，先分清楚「規格能力設定」、「硬性必算公式（算錯必壞）」與「可抄 Table E-4/E-5 建議值」。
2. **位元組拼接與 Native 兩倍規則**：先列 Byte 放高位；Native 4:2:2/4:2:0 的 `bits_per_pixel` 設兩倍但 `chunk_size` 寬度減半，總頻寬相抵。
3. **`rc_parameter_set` 四避坑**：門檻省略低 6 個 `0`、edge factor 有 1 小數位、offset 有號數、v1.1 YCbCr QP 門檻減 1。
4. **語法表與溝通方向**：語法表是閱讀流程圖，只看 Size 欄才知實際佔位元；先由解碼端給 Capability，編碼端再送出 PPS；`.dsc` 檔就是 `"DSCF" + PPS + Chunks`。

---

## 新手自我檢核（點開看解答）

<details>
<summary>❓ Q1：如果我在驗證時用 `8.0 bpp` 填進 `bits_per_pixel`，但忘記乘以 16 直接填進 `0x008`，會發生什麼事？</summary>

`bits_per_pixel` 帶有 **4 個 fractional bits**，填入 `0x008` 會被解碼器看成 `8 / 16 = 0.5 bpp`！不只低於規範最低合法值 `6.0 bpp`，還會讓整個 `chunk_size`、RC 扣除量與 HRD 算式完全崩潰。正確的 `8.0 bpp` 必須填 `8 × 16 = 128`（`0x080`）。

</details>

<details>
<summary>❓ Q2：在 `rc_parameter_set` 裡抄 Table E-4 的第一個門檻 `896` 時，為什麼不能直接寫 `0x380` 進去？</summary>

因為 PPS 的 `rc_buf_thresh[0..13]` 每個只分配了 **8 bits（1 byte）**，最大值只能寫 `255`！規格書設計在硬體讀取時會自動在最低位補上 **6 個 `0`**（乘以 64），所以你必須先把 `896 >> 6` 除以 64，只填入 **`14`（`0x0E`）**。

</details>

<details>
<summary>❓ Q3：看到 Table 4-9 的 `Y_syntax_element()` 裡有 `if (((grpNum % 4) == 3) ...)`，這段 `if` 本身在位元流裡佔幾個 bit？</summary>

**0 個 bit！** `if`、`else`、`for` 只是規格書用來說明「什麼條件下該去讀或寫哪個欄位」的邏輯敘述；只有表格中間 `Size (Bits)` 欄位有明確數字（例如 `1 Flag`、`5 Unsigned`、`Variable`）的語法元素，才會真正佔用位元流裡的位元。

</details>

---
[← 上一章：Part 6 解碼端鏡像還原與硬體實作觀點](06_解碼端鏡像還原與硬體實作觀點.md) ｜ [🏠 回主目錄](README.md) ｜ [下一章：Part 8 附錄：縮寫詞典與原文頁碼對照 →](08_附錄_零基礎縮寫詞典與原文頁碼對照.md)
