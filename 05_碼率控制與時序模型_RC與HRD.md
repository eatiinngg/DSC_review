[← 上一章：Part 4 位元流打包工廠：熵編碼與子串流多工](04_位元流打包工廠_熵編碼與子串流多工.md) ｜ [🏠 回主目錄](README.md) ｜ [下一章：Part 6 解碼端鏡像還原與硬體實作觀點 →](06_解碼端鏡像還原與硬體實作觀點.md)

# Part 5：碼率控制與時序模型 — RC 三水桶與 HRD 時序大解密

> 💡 **一句話看懂本章**：**碼率控制（RC）** 靠編解碼兩端同步計算同一個虛擬水桶（`rcModelFullness`）來決定每組畫質 `QP`，既讓複雜處不溢位、平坦處細膩不出現色帶（**Flatness**），又精準對齊 **HRD** 的雙向延遲，保證任何合法線材與晶片都既不塞爆也不斷糧！

📌 **本章對應原 PDF**：Section 3.6（Rate Control）、Section 3.7（Timing）、Section 6.8（RC Algorithm）、Annex E（Derivation of RC Parameters）、Annex F（HRD）、Annex G（Slice Timing Examples），頁碼 **p.43–49, p.107–125, p.141–155**（並補充對照 Section 7.3, p.128）。

🎯 **本章學習目標**：
1. 徹底分清楚全書最易混淆的 **「三個水桶」**：編碼實體 Buffer、解碼實體 Buffer、以及兩端共算的 RC 虛擬模型。
2. 用時序圖看懂 **不傳 QP 卻能兩端同步算出相同 QP** 的關鍵機制。
3. 破解 `rcModelFullness` 為什麼是負數（`-8192 ～ 0`），以及線性轉換 `Offset / Scale` 的三大任務。
4. 搞懂 **長期 RC（15 個速限區間）**、**短期 RC（油門煞車微調）** 與 **Flatness（平坦度覆寫）** 如何聯手調出好畫質。
5. 完整推導全書共用案例（**1920 寬、8 bpc RGB、8 bpp、1 slice/line**）的 HRD 緩衝區與延遲數字。
6. 看懂實務系統加上 **HBlank** 與 **1 / 2 / 4 Slices/Line**（Annex G）後，硬體排程與記憶體怎麼變。

---

## 5.1 先建立全章最關鍵的圖：這「三個水桶」絕不要混在一起！（原 PDF Sec 3.7.1, 7.3, App C, p.44, 128, 137）

讀 DSC 規格書最容易崩潰的原因，就是規格書一下說 Buffer 滿了、一下又說負數、一下又說解碼端與編碼端互補。請先把這三個水桶用不同角色釘死在腦海裡：

```text
+-----------------------------------+    傳輸線 (固定 bpp)    +-----------------------------------+
| 🪣 水桶 A：【編碼端實體 Buffer】   | =====================> | 🪣 水桶 B：【解碼端實體 Buffer】   |
|  ‧ 真實的晶片 SRAM 記憶體         |                        |  ‧ 真實的晶片 SRAM 記憶體         |
|  ‧ 裝實際位元流（含 HBlank/SSM）  |                        |  ‧ 裝收到的位元流                  |
+-----------------------------------+                        +-----------------------------------+

                    ┌────────────────────────────────────────────────────────┐
                    │ 🧮 水桶 C：【RC 虛擬緩衝模型 (兩端各算一份一模一樣)】  │
                    │  ‧ 純數學計數器，不是實體記憶體！                      │
                    │  ‧ 從「編碼端視角」記帳：複雜就升高、好壓就降低        │
                    │  ‧ 當這桶「滿」時，代表現實中解碼端水桶 B「快空了」    │
                    └────────────────────────────────────────────────────────┘
```

- **🪣 水桶 A（編碼端實體 Rate Buffer）**：真正存壓縮位元的硬體記憶體；實作時容量通常要大於演算法算出來的最小值（因為還要消化 SSM Balance FIFO、HBlank 等）。
- **🪣 水桶 B（解碼端實體 Rate Buffer）**：螢幕端真正收位元流等待解碼的硬體記憶體；當水桶 A 滿時，理想下水桶 B 是空的（兩者互補）。
- **🧮 水桶 C（RC 虛擬模型 `bufferFullness` / `rcModelFullness`）**：**兩端晶片裡面各跑一個一模一樣的「虛擬記帳本」**，專門用來算出下一組該用哪個 `QP`！它永遠站在編碼端視角記帳，跟實體記憶體大小不同（App C, p.137）。

![圖 5-1：編碼端與解碼端的實體水位互補，RC 記帳本跟著編碼端](assets/fig_p05_01_three_buckets.png)

---

## 5.2 不傳 QP，解碼端怎麼能同步算出一樣的 QP？（原 PDF Sec 3.6, 7.3, p.43, 128）

看懂了水桶 C，你就能秒懂為什麼位元流裡不用傳 `QP`：
因為編碼端花幾個 bit 送出 Group 0，解碼端解開 Group 0 時**也會數到一模一樣的 bit 數**（`codedGroupSize` 與 `rcSizeGroup`）！唯一解碼端猜不到的是「**後面幾組是不是一大片平滑漸層**」，所以編碼端只多送了一個超小的 **Flatness 旗標**（嵌在 Y 子串流，Sec 6.6.3, p.104），其餘兩端用同一套 RC 規則各自推算，就能做到每組 **QP 位元級同步**！

```mermaid
sequenceDiagram
    participant ENC as 編碼端 RC (水桶 C)
    participant BS as 位元流 (不傳 QP!)
    participant DEC as 解碼端 RC (水桶 C 分身)

    Note over ENC,DEC: 初始條件 (PPS 給定相同 rc_model_size, initial_offset...)
    ENC->>ENC: 編完 Group 0 (花 N bits，偵測 Flatness)
    ENC->>BS: 送出 Group 0 位元流 (+ Flatness 旗標)
    BS->>DEC: 收到並解開 Group 0 (也剛好耗用 N bits + 讀到 Flatness)
    par 兩端平行計算後續 Group 的 QP
        ENC->>ENC: 更新 bufferFullness (+N - 這段時間送走的 bit) -> 查 Range -> 算 QP
    and
        DEC->>DEC: 更新 bufferFullness (+N - 這段時間送走的 bit) -> 查 Range -> 算 QP
    end
    Note over ENC,DEC: 兩端算出 100% 相同的 primaryQp 用於後續 Group！
```

*(硬體小細節：為讓解碼器有充裕的時脈完成這套計算，規格特意在 Long-term RC 路徑留了多 1 個 Group Time 的管線空間，Group 0 的結果經短期 RC 影響 Group 2，經長期 RC 影響 Group 3，見 Fig 6-13, p.108。)*

---

## 5.3 Buffer Level Tracker 與為何 `rcModelFullness` 是負數？（原 PDF Sec 6.8.1–6.8.2, Fig 6-14～6-15, p.107–115）

### 1. Buffer Level Tracker：會記帳與防呆的漏桶
每編／解一組像素，Tracker 就像漏桶一樣記帳：
- **進水**：加上剛剛這組實際產生的 bit 數（`codedGroupSize`）。
- **出水**：減去這組依 `bits_per_pixel` 該送出的 bit 數（`bitsPerGroup`，在 `initial_xmit_delay` 初始累積期內先不扣水，讓水桶先蓄水）。
- **防見底保護**：
  - **CBR 模式（`vbr_enable = 0`）**：發現下一組快見底（可能 `< 0`）時，立刻拉起 **`forceMpp = 1`**，強制用 MPP 多產生 bit 補水！
  - **VBR 模式（`vbr_enable = 1`）**：水位若減到變負數，直接夾成 `0`（代表停止送資料、省電），並累計減掉的量（`bitsClamped`）供算實際 Chunk 大小。

### 2. 為什麼 `rcModelFullness`「空」是 `-8192`、「滿」是 `0`？（Sec 6.8.2, p.113）
這是很多工程師翻開規格書就想關掉的那一頁——為什麼水位要搞成負數？其實先用正數想一遍，再把數線往左搬 `8192` 就秒懂了：

```text
直覺正數水位（0 = 空，8192 = 滿）：
  [空] 0 ─────────────────────────────── 4096 ─────────────────────────────── 8192 [滿]

規格書平移後（全部減去 rc_model_size = 8192）：
  [空] -8192 ─────────────────────────── -4096 ─────────────────────────────── 0 [滿 (危險區!)]
```

**為什麼刻意要把「滿水位」放在 `0`？**（原 PDF Sec 6.8.2, p.113）
因為等一下做線性轉換要乘上一個縮放倍率 `rcXformScale`（精度只有 3 個小數位，步階較粗，會有乘法量化誤差）：
- 當乘法乘在 **`0` 附近**（滿水位危險區！）時：**`粗糙倍率 × 接近 0 = 誤差也幾乎是 0`**！所以水桶快溢位時，判斷受到的影響最小。
- 所有乘法誤差都被巧妙推到 `-8192`（空水位安全區）那邊去了，那裡離溢位最遠，影響較小。

> ⚠️ **8192 是「RC 模型的刻度」，不是桶子容量**：`bufferFullness` 永遠是非負數，上限也不是 8192（5.5 節的算例是 15,744 bits）。會變成負數範圍的是轉換後的 `rcModelFullness`（p.107）。

### 3. 線性轉換 `Offset` 與 `Scale` 的三大任務（拆解 Fig 6-15, p.113–115）
我們要把正數 `bufferFullness` 經過 `rcModelFullness = (rcXformScale * (bufferFullness + rcXformOffset)) >> 3` 轉成虛擬水位，目的只有三個：

1. **任務一（開頭撐過初始延遲）**：前 `initial_xmit_delay` 期間只進不出，水位會一路上升，所以 `Offset` 同步往下降（每組減 `3 * bpp`）來抵銷。但 `Offset` 一開始離 `0` 太近，會讓可用範圍變短，所以 `Scale` 先放大（例如 `4.0`），再慢慢降回 `1.0`。
2. **任務二（多給第一行與 4:2:0 第二行預算）**：第 1 行沒有上一行當參考，特別難壓；`Offset` 在第 1 行刻意多降一點（`first_line_bpg_offset`，預設 15 bpg），假裝水桶還沒那麼滿，讓第 1 行能大膽多花 bit 顧畫質，後面行數再靠 `nfl_bpg_offset` 慢慢把債還清。
3. **任務三（結尾平穩收乾淨）**：Slice 快結束時，**`Offset` 往上爬**，RC 會覺得桶子變滿而省 bit，讓真實水位收在 `initial_xmit_delay * bpp - numExtraMuxBits` 以下。`Offset` 上升又會讓可用範圍變短，所以 **`Scale` 跟著放大**把範圍撐回來。

> 💡 **一句話分工：`Offset` 管水位，`Scale` 管尺的長度。** 規格寫明 Scale 的用途是避免 RC 模型的可用範圍縮小（p.113）。用共用算例（1920 寬、8 bpp／8 bpc）看「空桶」落在哪裡：
>
> | 時間 | 空桶加上 Offset | 不放大會怎樣 | 乘上 Scale 後 |
> | :-- | :-- | :-- | :-- |
> | 開頭 | `0 + (6144 - 8192) = -2048` | 空桶看起來已經 3/4 滿 | `-2048 × 4.0 = -8192`，正好是「空」 |
> | 中段 | 約 `-8192` | 不用放大 | `× 1.0` |
> | 結尾 | 約 `-3850` | 空桶看起來已經半滿 | `× 約 2.1`，回到約 `-8192` |
>
> *(結尾的數字是本指南估算：`numExtraMuxBits` 取保守值 246，沒有做 Mux Word 對齊微調。)*

![圖 5-2：Offset 讓尺變短，Scale 把它拉回 -8192 到 0](assets/fig_p05_02_scale_ruler.png)

```text
把 Fig 6-15 拆成兩段看就清楚了：
  [階段 1：初始延遲期間] 真實水位向上衝 ──> Offset 向下抵銷；Scale 從高倍降回 1.0，保持尺的長度
  [階段 2：第 2 行～結尾] Offset 慢慢往上爬，壓低水位 ──> Scale 放大，把變短的尺撐回來 ──> 收在 (4096 - numExtraMuxBits) bits 以下
```

---

## 5.4 長期 RC（速限範圍）vs 短期 RC（油門煞車）vs 平坦度覆寫（原 PDF Sec 6.8.3–6.8.5, p.116–123）

這三個模組聯手決定每一組最終的 `primaryQp`，用開車來比喻最直覺：

```mermaid
flowchart LR
    RC["rcModelFullness<br/>虛擬水位 (-8192 ~ 0)"] --> LT["長期 RC (Sec 6.8.3)<br/>查 14 個門檻分出 15 區<br/>決定「速限範圍」minQp ~ maxQp<br/>與目標調整 bpgOffset"]
    LT --> ST["短期 RC (Sec 6.8.4)<br/>看上組花多少 bit：<br/>「踩油門或踩煞車」微調 stQp"]
    ST --> FL["Flatness 覆寫 (Sec 6.8.5)<br/>前方一片平滑?<br/>強制急降 QP 防色帶!"]
    FL --> OUT["最終 primaryQp<br/>(兩端同步送進量化器)"]
```

### 1. 長期 RC：15 個水位的「速限範圍」（Sec 6.8.3, Fig 6-16, p.116）
利用 14 個門檻 `rc_buf_thresh[0..13]` 把 `-rc_model_size ～ 0` 切出 **Range 0 ～ Range 14** 共 15 個區間：
- 水位越接近空（Range 0）：給予極低 `minQp/maxQp`（8 bpp／8 bpc 為 `0 ～ 4`，Table E-5），且 `bpgOffset = +2` 鼓勵多花 bit 把畫質做滿。
- 水位越接近滿（Range 14）：收緊成高 `minQp/maxQp`（同一設定下為 `12 ～ 13`），且 `bpgOffset = -12` 強力煞車省 bit。

### 2. 短期 RC：三條主路徑微調 `stQp`（Sec 6.8.4, Fig 6-17, p.117–120）
拿到長期 RC 給的目標 bit 數 `rcTgtBitsGroup` 後，短期 RC 會**先**檢查三種優先情況（Fig 6-17, p.118）：快塞爆（`bufferFullness + rcXformOffset > -172`，Native 4:2:2 為 `-224`）就直接用 `range_max_qp[14]`；快見底就用 `minQp`；再看是否處於省 bit 狀態（`bitSaveMode`）。都不成立，才看前一組實際花掉多少 bit，走下面三條路：
- **花太多（`codedGroupSize > tgtPlusOffset` 且水位夠高）**：執行 **QP 調升邏輯（Fig 6-18）**，依超過的幅度把 `stQp` 往上加（踩煞車減碼率）。
- **省太多（`codedGroupSize < tgtMinusOffset` 且 `rcSizeGroup < tgtMinusOffset`）**：代表畫面很容易壓，`stQp = prevQp - 1`（放鬆一點提升畫質）。
- **剛好落在目標區間內**：維持 **`stQp = prevQp`** 不亂跳！
*(DSC v1.2 起在連續使用 MPP 或高活動區還多了 `bitSaveMode` 省 bit 機制，細節收於折疊區。)*

### 3. Flatness 覆寫：破除「平坦很好壓該省 bit」的誤區！（Sec 6.8.5, p.121–123）
很多新手會直覺以為：「背景天空平滑很好壓，QP 可以拉高省 bit 吧？」
**大錯特錯！** 人眼對雜亂草叢裡的小誤差完全看不出來，但只要在**平滑漸層（像夕陽天空、純色漸層 UI）**上有一點點量化階梯誤差，就會變成一條條超明顯的 **色帶（Banding）**！
因此編碼器一旦預先偵測到前方「從複雜區進入平坦區」：
- **有點平坦（Somewhat flat，`type = 0`）**：`primaryQp` 直接 **減 4**（最低到 0）。
- **非常平坦（Very flat，`type = 1`）**：`primaryQp` 直接急降鎖定到極低值 **`veryFlatQp = 1 + 2 * (bpc - 8)`**（8 bpc 時直接變 **`1`**！）。
- **兩個生效條件（p.123）**：
  - QP 要在 `flatness_min_qp ～ flatness_max_qp` 之間才會送旗標（8 bpp／8 bpc 為 `3 ～ 12`）。
  - `primaryQp` 已等於 `range_max_qp[14]`（快塞爆）時**不調降**，先保住緩衝區。
- *(註：DSC v1.2 起，非首行的第 1 組也會在未超限時視同 Very flat 處理，Sec 6.8.5.2, p.123。)*

```text
QP 變化示意（從複雜邊緣區突然走進平滑天空）：
QP
12 |  *───*───* (高 QP 撐過複雜紋理)
 8 |          └─ (Somewhat flat: 減 4)
 4 |
 1 |             └─────*───*───* (Very flat: 瞬間跳降到 1，大幅減少漸層色帶)
   +-----------------------------------> Group 時間
```

---

## 5.5 HRD 時序模型與共用算例全推導（原 PDF Sec 3.7.1, 3.7.3, App E, F, p.44–49, 141–147）

> 💡 **生活化比喻：看線上影片先緩衝再播放**
>
> **虛擬參考解碼器（HRD）** 就像一個標準化的「網路播片檢驗官」：
> 1. 編碼端開機先憋 **`initial_xmit_delay`** 個像素時間才開始往外發資料（避免一開始還沒存夠就斷貨）。
> 2. 解碼端收到第一包後，也先憋 **`initial_dec_delay`** 個像素時間把水桶裝到安全水位，再開始吐出畫面第一顆像素！
> 3. 兩邊的緩衝時間加起來，就等於總緩衝延遲 `hrdDelay`——只要編碼端憋住＋解碼端憋住的總延遲固定，整個系統就永遠不斷糧也不溢位！

### 全書共用算例實戰：`1920` 寬、8 bpc RGB、8 bpp、一行 1 Slice（依據 Table E-1, E-2, E-4, E-5, p.141–144）

我們用規格書的建議公式（假設 `slice_height >= 42` 例如 108 或 1080），把這組全書共用算例從頭推導到底：

1. **基本參數**：
   - `slice_width = 1920`，`bits_per_pixel = 8.0`，`bits_per_component = 8`
   - `groupsPerLine = ceil(1920 / 3) = 640` 組/行
   - `chunk_size = ceil(8.0 * 1920 / 8) = 1920` bytes/行
2. **查表建議參數（Table E-4 & E-5 `8 bpp / 8 bpc`, p.143–144）**：
   - `rc_model_size = 8192` bits
   - `initial_offset = 6144` bits
   - `initial_xmit_delay = 512` pixel times（對應 $512 \times 8 = 4096$ bits）
   - `first_line_bpg_offset = 15` bits/group
   - `initial_scale_value`：公式 `8192 / (8192 - 6144) = 4.0`，因帶 3 個 fractional bits（$\times 8$），PPS 存入 **`32`**。
   - `scale_decrement_interval`：`640 / (8 * (4.0 - 1.0)) = 640 / 24 ≈ 26.67` 組（規格沒寫取整方向，存成整數時需對照 DSC C Model v1.57 確認）。
3. **推算 HRD Buffer 上限與兩端延遲（Table E-1 & E-2, p.141–142）**：
   - **最小碼率緩衝區大小 `minRateBufferSize`**（Table E-1 給的是上界）：
     $$8192 - 6144 + \lceil 512 \times 8 \rceil + 640 \times 15 = 2048 + 4096 + 9600 = \mathbf{15,744\text{ bits}}$$
   - **總 HRD 延遲 `hrdDelay`**：
     $$\lceil 15,744 / 8 \rceil = \mathbf{1,968\text{ pixel times}}$$
   - **解碼端初始等待 `initial_dec_delay`**：
     $$1,968 - 512 = \mathbf{1,456\text{ pixel times}}$$
4. **補充對照：規格書 `12 bpp` 範例（Sec 3.7.3, p.48）**：
   - 若 HRD Buffer = `19,836` bits、碼率 = `12 bpp` → `hrdDelay = ceil(19,836 / 12) = 1,653` pixel times；扣掉 `initial_xmit_delay = 341` → `initial_dec_delay = 1,653 - 341 = 1,312` pixel times！

---

## 5.6 實戰時序進化：加上 HBlank 與 1 / 2 / 4 Slices/Line（原 PDF App G, p.148–155）

**最重要的一句話先記住**：不管線路上加上了 **水平消隱期（HBlank）**，還是一行切成 **2 個或 4 個 Slice**，**DSC 核心 RC 演算法與虛擬水桶公式「完全不變」**！改變的只是真實硬體系統必須額外多等一下、多準備一點實體緩衝區而已（App G.2, p.148）。

我們把複雜的 Fig G-1 ～ G-3 拆開，一次只加一個變因：

1. **加上 HBlank（1 Slice/Line，Fig G-1, p.149–150）**：
   - 因為每行有一段 `HBlank` 不能傳資料，傳輸線必須跑得比原本的理想速率 `R1` 更快（新速率 `R2 = P / (L - HBlank)`），在有效顯示時間內把整行的 bit 提早「衝刺送完」。
   - 提早到的 bit 會在 HBlank 期間塞在接收端等待，因此實務系統解碼開跑要多等一個 `HBlank`，實體緩衝區也要比理想模型多備好 **`HBlank * R1 * bpp` bits**（按像素速率 `R1` 換算之有效頻寬）才不會在衝刺結束前溢位！
2. **一行 2 Slices / 4 Slices 同步平行解碼（Fig G-2, G-3, p.151–155）**：
   - 還記得 Part 1 的交錯順序（`左 Chunk 1 → 右 Chunk 1 → 左 Chunk 2 → 右 Chunk 2`）嗎？為了讓 2 顆或 4 顆解碼器以「顯示速率的 1/2 或 1/4」平順地**連續吐出整條掃描線（part 1 接續 part 2 不中斷）**，**part 1 必須刻意延後動工**，好讓 part 2 接得上。要等多久，看初始解碼延遲和 slice 寬度的關係：
     - **2 Slices/Line（Fig G-2）**：part 2 等到自己的 **Chunk 2** 進來時開始解，part 1 對齊這個時間往前排。
     - **4 Slices/Line（Fig G-3）**：這個例子的初始解碼延遲比一個 slice 還寬，part 2 要等到 **Chunk 3**（p.155），不能直接套用「等 Chunk 2」。
   - 因為延後動工、但 Chunk 1 已經提早收進來了，實體緩衝區必須容納這段刻意等待期間累積的資料（例如 2 Slices/Line 保守上界為多加 `(slice_width - initial_dec_delay) * bits_per_pixel` bits，App G.2.2, p.152）。

---

## 5.7 原 PDF 規格矛盾與疑似筆誤總整理（務必標註確認！）

在深入實作 Sec 6.8 與 Annex E–G 時，規格書文本有幾處明確的單位或筆誤衝突，依 **DSC C Model > Table > Figure > Text** 原則整理如下，實作前**需對照 DSC C Model v1.57 確認**，切勿自行猜測修改：

| # | 位置 | 原文寫法與矛盾點 | 實務處理建議 |
| :--- | :--- | :--- | :--- |
| **1** | **Sec 6.8.1, p.112** (`forceMpp` 的 `bugFixCondition`) | 同一行判斷式左邊拿 `(numBitsChunk + maxBitsPerGroup + 8 > 8 * chunk_size)` 跟 **bits** 比，但右邊 `bugFixCondition && (numBitsChunk + maxBitsPerGroup + 8 == chunk_size)` 卻直接拿 bit 數和 **byte** 單位的 `chunk_size` 比。 | 極疑似漏寫 `8 *` 的筆誤，**需對照 DSC C Model v1.57 確認**。 |
| **2** | **Table 4-1, p.59–60** vs **Sec 6.8.2, p.115** | `nfl_bpg_offset`、`slice_bpg_offset`、`nsl_bpg_offset` 的 Format 欄寫 `11 fractional bits`（Sec 6.8.2 亦寫 11 fractional bits），但 Table 4-1 Definition 卻寫 `rounded up to 16 fractional bits`。 | 依硬體欄位位元數與 Sec 6.8.2 應為 11 fractional bits，**需對照 DSC C Model v1.57 確認**。 |
| **3** | **Annex G.2.2–G.2.3, p.152, 155** | 內文出現 `chunk_size * bits_per_pixel bits` 與 `(chunk_size - remainder...) * bits_per_pixel` 等寫法，把 `chunk_size` 當作像素數；但 PPS Table 4-1 (p.58) 定義 `chunk_size` 單位是 **byte**（此處文意實指一個 chunk 對應的 `slice_width` 像素數）。 | 引用時已加註單位區分。 |
| **4** | **Table 4-1, p.58** vs **Sec 7.3, p.128** | `initial_dec_delay` 單位在 Table 4-1 寫 **pixel time**（原生 4:2:2/4:2:0 為 container pixel time），但 Sec 7.3 內文寫 `group times`。 | 依表格優先權採 **pixel time**（或 container pixel time）。 |
| **5** | **Annex G.2.1, p.150** vs **Fig G-1, p.149** | 內文說接收端要多準備 `HBlank * R1` **bits**，但 `R1` 是像素速率，相乘得到的是像素數。Fig G-1 標的傳輸速率是 `R1 * bpp`。 | 內文疑似漏了 `* bpp`。本章依 Figure > Text 採 `HBlank * R1 * bpp`，**需對照 DSC C Model v1.57 確認**。 |
| **6** | **Sec 4.2.2, p.65** vs **Sec 6.8.1, p.111** | p.65 說 CBR 只有 Slice 尾端的 Chunk 才需要補 `"0"`，前面的 Chunk 不需要。p.111 卻說 `adjustmentBits` 是讓 Chunk 對齊 byte 而填的 `"0"` bit，而且 CBR 每行都相同。 | 兩處說法不一致，不自行裁決，**需對照 DSC C Model v1.57 確認**。 |
| **7** | **Sec 6.8.1, p.112** | 內文說用 `bitsClamped` 決定實際 Chunk 大小的方法見 **Sec 4.2.2**，但那一節講的是 CBR；VBR 的公式在 **Sec 4.2.3**（p.66）。 | 疑似章節編號誤植，查 VBR Chunk 大小請看 Sec 4.2.3。 |
| **8** | **Sec 6.8.4, p.117** (`predActivity`) | `native_420` 那一行的 `MAX(predictedSize[0], predictedSize[1] + predictedSize[2];` 少了一個右括號。 | 疑似應為 `MAX(predictedSize[0], predictedSize[1] + predictedSize[2])`，**需對照 DSC C Model v1.57 確認**。 |

---

## 5.8 進階規格對照折疊區

<details>
<summary>📐 進階規格對照：Buffer Level Tracker 完整公式、CBR forceMpp 與 VBR Clamp（原 PDF Sec 6.8.1, p.109–112）</summary>

1. **逐像素累積應扣位元 `bitsPerGroup`（Sec 6.8.1, p.110）**：
   ```c
   for (i = 0; i < pixelsInGroup; ++i) {
       pixelCount++;
       if (pixelCount >= initial_xmit_delay) {
           bpgFracAccum += bits_per_pixel & 0xf; // 4 fractional bits
           bitsPerGroup += (bits_per_pixel >> 4) + (bpgFracAccum >> 4);
           numBitsChunk += (bits_per_pixel >> 4) + (bpgFracAccum >> 4);
           bpgFracAccum &= 0xf;
       }
       if (((pixelCount - initial_xmit_delay) % sliceWidth) == 0)
           bpgFracAccum = 0;
   }
   ```
   *(註：`sliceWidth` 在 Native 4:2:2/4:2:0 下為 `slice_width >> 1`。)*
2. **行尾 Chunk 對齊補位 `adjustmentBits`（p.111）**：當 `pixelsInGroup + chunkPixelTimes >= sliceWidth` 時，計算該行剩餘像素應扣位元 `modBitsPerGroup`，補足至整數 byte（`0 ～ 8` bits）。
3. **CBR 模式防欠載 `forceMpp`（p.112）**：
   ```c
   maxBitsPerGroup = (bits_per_pixel * 3 + 15) >> 4;
   forceMpp = (pixelCount > initial_xmit_delay) && (bufferFullness < maxBitsPerGroup - pixelsPerGroup);

   // 行尾前一個 Group 額外檢查，預留充足位元給最後補齊整數 byte 的 0 padding bits：
   bugFixCondition = (bits_per_pixel * slice_width) & 0xf;
   if ((numBitsChunk + maxBitsPerGroup + 8 > 8 * chunk_size) ||
       (bugFixCondition && (numBitsChunk + maxBitsPerGroup + 8 == chunk_size))) // 原文如此，需對照 C Model 確認
       forceMpp = (pixelCount > initial_xmit_delay) && (bufferFullness - 8 < maxBitsPerGroup - 3);
   ```
4. **VBR 模式夾限（p.112）**：若 `bufferFullness < 0`，則 `bitsClamped += -bufferFullness; bufferFullness = 0;`；僅在行尾前一個 Group 仍保留 `forceMpp` 檢查以利 byte 對齊。

</details>

<details>
<summary>📐 進階規格對照：Linear Transformation 六條更新規則與 Scale 控制（原 PDF Sec 6.8.2, p.113–115）</summary>

```c
rcModelFullness = (rcXformScale * (bufferFullness + rcXformOffset)) >> 3;
```
- **起始值**：`rcXformOffset = initial_offset - rc_model_size`（以 **11 fractional bits** 精確度運算）；`rcXformScale = initial_scale_value`。
- **每個 Group 對 `rcXformOffset` 疊加的 6 條規則（p.113）**：
  1. 初始延遲期間（p.113 沒寫明邊界那一像素算不算在內，需對照 DSC C Model v1.57 確認）：**減** `bits_per_pixel * 3`
  2. 整個 Slice 期間：**加** `slice_bpg_offset`
  3. Slice 第 1 行：**減** `first_line_bpg_offset`
  4. 非第 1 行（含第 2 行）：**加** `nfl_bpg_offset`
  5. Slice 第 2 行（僅 Native 4:2:0）：**減** `second_line_bpg_offset`
  6. 非第 2 行（含第 1 行，僅 Native 4:2:0）：**加** `nsl_bpg_offset`
  - 第 1 行結束後立刻減掉 `second_line_offset_adj`；一旦 `rcXformOffset` 降到 `final_offset - rc_model_size` 以下後，不得再超過該上限。
- **Scale 控制（p.115）**：
  - 開頭：每 `scale_decrement_interval` 組將 `rcXformScale` 減 `1`（即 `0.125`），直到降為 `8`（代表 `1.0`）。
  - 結尾（當 `scale_increment_interval != 0`）：同時滿足 `rcXformOffset > -rc_model_size`、`pixelCount >= initial_xmit_delay` 且非第 1 行時，下一組設 `rcXformScale = 9`，之後每 `scale_increment_interval` 組加 `1`。

</details>

<details>
<summary>📐 進階規格對照：Short-term RC 完整流程、bitSaveMode 與 Edge 判斷（原 PDF Sec 6.8.4, Fig 6-17～6-18, p.117–121）</summary>

1. **目標位元與容忍帶（Sec 6.8.4, p.120）**：
   ```c
   rcTgtBitsGroup = round(pixelsInGroup * bits_per_pixel) + bpgOffset + rcXformBpgOffset;
   tgtMinusOffset = rcTgtBitsGroup - rc_tgt_offset_lo;
   tgtPlusOffset  = rcTgtBitsGroup + rc_tgt_offset_hi;
   incrAmount     = (codedGroupSize - rcTgtBitsGroup) >> 1;
   ```
2. **DSC v1.2 新增 `bitSaveMode`（p.117–118）**：
   - 當非第 1 行且 Supergroup 無 Flatness 時追蹤：`mpSel >= 3` 連續兩組後 `bitSaveMode = 2`（強迫 `stQp = prevQp + 1`，上限暫放寬至 `adjustedMaxQp = MIN(2*bpc-1, maxQp+1)`）；若轉入 ICH 則至少維持 `bitSaveMode = 1`（`stQp = prevQp`）；高活動度（`predActivity >= bitSaveThresh`）時維持原值。
3. **極高水位急煞與低水位（Fig 6-17, p.118）**：
   - 若 `bufferFullness + rcXformOffset > -172`（Native 4:2:2 為 `-224`）：直接設 `stQp = range_max_qp[14]`、`maxQp = range_max_qp[14]`。
   - 若 `dsc_version_minor == 2 && bufferFullness < 192`：直接設 `stQp = minQp`。
   - 若前一組所有分量殘差皆為 0（無需位元）：`stQp = prevQp - 1`，且下限暫放寬為 `lowMinQp = MAX(maxQp - 4, 0)`。
4. **QP 調升邏輯（Fig 6-18, p.119）**：當花費超過 `tgtPlusOffset` 且 `bufferFullness >= 64` 時，比較當前活動度與前組比例 `rcSizeGroup * 2 < rcSizeGroupPrev * rc_edge_factor`（邊緣檢查），以及門檻 `rc_quant_incr_limit0` / `rc_quant_incr_limit1`，符合條件才把 `stQp = MIN(maxQp, curQp + incrAmount)`，最後夾限於 `[minQp, maxQp]`。

</details>

<details>
<summary>📐 進階規格對照：Flatness 偵測演算法與 Table 6-3 QP→qLevel 完整映射表（原 PDF Sec 6.8.5–6.8.6, p.121–125）</summary>

### 1. Flatness 偵測細節（僅編碼端，Sec 6.8.5.1, Fig 6-19, p.121–122）
- 以連續 4 個 Group 為 1 個 **Supergroup**（首個 Supergroup 從 Slice 第 2 組開始，搜尋不跨行）。
- `flatnessDetThresh = 2 << (bits_per_component - 8)`；`flatQLevel = MapQpToQlevel(MAX(0, primaryQp - 4))`。
- **Check 1**（左鄰 1 像素 + 當前 Group 3 像素，共 4 像素）對所有分量測 `MAX() - MIN()`：
  - 若 `<= flatnessDetThresh` → **Very flat**；
  - 否則若 `<= MAX(flatnessDetThresh, QuantDivisor[flatQLevel])` → **Somewhat flat**；
  - 若都失敗，改用 **Check 2**（當前 3 + 右 3，共 6 像素，行尾單像素 Group 跳過 Check 2）再測一次。
- 四組內只要「前組非平、這組平（`!prevIsFlat && groupIsFlat`）」就標記該組（`next_flatness_flag = 1`）。

### 2. Table 6-3：QP → `qLevelY` / `qLevelC` 完整映射表（Sec 6.8.6, p.125）
*(註：當 `convert_rgb == 0 && dsc_version_minor == 2` 時，`qLevelC` 須再執行 `MAX(0, qLevelC - 1)`。)*

| `primaryQp` | 8 bpc (`Y` / `C`) | 10 bpc (`Y` / `C`) | 12 bpc (`Y` / `C`) | 14 bpc (`Y` / `C`) | 16 bpc (`Y` / `C`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| **1** | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 |
| **2** | 0 / 2 | 0 / 2 | 0 / 2 | 0 / 2 | 0 / 2 |
| **3** | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 2 |
| **4** | 1 / 3 | 1 / 3 | 1 / 3 | 1 / 3 | 1 / 3 |
| **5** | 2 / 3 | 2 / 3 | 2 / 3 | 2 / 3 | 2 / 3 |
| **6** | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 4 | 2 / 4 |
| **7** | 3 / 4 | 3 / 4 | 3 / 4 | 3 / 4 | 3 / 4 |
| **8** | 3 / 5 | 3 / 5 | 3 / 5 | 3 / 5 | 3 / 5 |
| **9** | 4 / 5 | 4 / 5 | 4 / 5 | 4 / 5 | 4 / 5 |
| **10** | 4 / 6 | 4 / 6 | 4 / 6 | 4 / 6 | 4 / 6 |
| **11** | 5 / 6 | 5 / 6 | 5 / 6 | 5 / 6 | 5 / 6 |
| **12** | 5 / 7 | 5 / 7 | 5 / 7 | 5 / 7 | 5 / 7 |
| **13** | 5 / 8 | 6 / 7 | 6 / 7 | 6 / 7 | 6 / 7 |
| **14** | 6 / 8 | 6 / 8 | 6 / 8 | 6 / 8 | 6 / 8 |
| **15** | 7 / 8 | 7 / 8 | 7 / 8 | 7 / 8 | 7 / 8 |
| **16** | — | 7 / 9 | 7 / 9 | 7 / 9 | 7 / 9 |
| **17** | — | 7 / 10 | 8 / 9 | 8 / 9 | 8 / 9 |
| **18** | — | 8 / 10 | 8 / 10 | 8 / 10 | 8 / 10 |
| **19** | — | 9 / 10 | 9 / 10 | 9 / 10 | 9 / 10 |
| **20** | — | — | 9 / 11 | 9 / 11 | 9 / 11 |
| **21** | — | — | 9 / 12 | 10 / 11 | 10 / 11 |
| **22** | — | — | 10 / 12 | 10 / 12 | 10 / 12 |
| **23** | — | — | 11 / 12 | 11 / 12 | 11 / 12 |
| **24** | — | — | — | 11 / 13 | 11 / 13 |
| **25** | — | — | — | 11 / 14 | 12 / 13 |
| **26** | — | — | — | 12 / 14 | 12 / 14 |
| **27** | — | — | — | 13 / 14 | 13 / 14 |
| **28** | — | — | — | — | 13 / 15 |
| **29** | — | — | — | — | 13 / 16 |
| **30** | — | — | — | — | 14 / 16 |
| **31** | — | — | — | — | 15 / 16 |

</details>

<details>
<summary>📐 進階規格對照：Annex E 參數推導公式與建議預設值速查（原 PDF App E, Table E-1～E-5, p.141–145）</summary>

1. **常用常數（Table E-4, p.143）**：
   - `rc_model_size = 8192`、`rc_edge_factor = 6`（代表 `3.0`）、`rc_tgt_offset_hi = 3`、`rc_tgt_offset_lo = 3`。
   - `rc_buf_thresh[0..13]`：`896, 1792, 2688, 3584, 4480, 5376, 6272, 6720, 7168, 7616, 7744, 7872, 8000, 8064`（存進 PPS 時右移 6 位、省略低 6 個 `0`）。
2. **關鍵推導公式（Table E-1, E-2, p.141–143）**：
   - `first_line_bpg_offset`：`slice_height >= 8` 時為 `12 + floor(0.09 * MIN(34, slice_height - 8))`；否則為 `2 * (slice_height - 1)`。
   - `numExtraMuxBits`：保守估計 `(muxWordSize + maxSeSize_Y - 2) + 2 * (muxWordSize + maxSeSize_C - 2)`（Native 4:2:2 改為 `+ 3 * (...)`），若 `sliceBits - numExtraMuxBits` 非 `muxWordSize` 倍數可再向下微調至對齊。
   - `scale_increment_interval`：若過大超過 16-bit 上限 `65,535`，應依 **Table E-3** 縮小 `slice_height`（如 `2048×4096` 改為 `2048×2048`）。
   - `dsc_version_minor == 1 && convert_rgb == 0` 時：所有 QP 門檻（`range_min/max_qp`、`flatness_min/max_qp`、`rc_quant_incr_limit0/1`）建議一律 **減 1**（Table E-2, p.143）。

</details>

---

## 本章重點回顧

1. **分清三個水桶**：實體編碼 Buffer、實體解碼 Buffer、以及兩端共算的 RC 虛擬模型（永遠用編碼端視角記帳，且把滿水位設在 `0` 以降低縮放誤差的影響）。
2. **兩端不傳 QP 也能同步**：全靠相同的初始參數、每組相同的 `codedGroupSize` / `rcSizeGroup`，以及唯一額外傳送的 Flatness 旗標。
3. **三層控管 QP**：長期 RC 定區間速限、短期 RC 看耗費微調、Flatness 遇平滑漸層強制急降 QP 保護畫質不出現色帶。
4. **HRD 與共用算例**：1920 寬 / 8 bpc RGB / 8 bpp / 1 slice/line 下，最小緩衝 `15,744 bits`、總延遲 `1,968`、編碼等待 `512`、解碼等待 `1,456` pixel times。
5. **HBlank 與多 Slice**：完全不改演算法或 RC，只影響真實系統需多準備的實體等待與緩衝空間。

---

## 新手自我檢核（點開看解答）

<details>
<summary>❓ Q1：既然兩端有相同的 RC 虛擬模型，`bufferFullness` 本來就是非負數，為什麼還要轉成 `-8192 ～ 0` 的 `rcModelFullness`？</summary>

為了讓乘法的精度誤差落在比較不危險的地方。`bufferFullness` 本身一直是非負數，變的是轉換後的 `rcModelFullness`。線性轉換裡的倍率 `rcXformScale` 精度有限（只有 3 個小數位），把「滿水位（最容易溢位的危險區）」平移到數字 `0` 附近時，即使倍率有粗糙誤差，乘上接近 `0` 的數值後誤差還是接近 `0`，所以緩衝區快滿時判斷最準。

</details>

<details>
<summary>❓ Q2：Flatness 偵測既然偵測到後面是一大片「很平坦」的天空，為什麼反而把 `primaryQp` 直接降到 `1`，不怕把緩衝區塞爆嗎？</summary>

通常不怕，原因有兩個：

1. **平坦區本來就好壓**：純色或平滑漸層的預測通常很準，殘差很小，就算 QP 降到 `1` 也花不了多少 bit。
2. **規格有煞車**：`primaryQp` 已等於 `range_max_qp[14]`（緩衝區快滿）時，不會執行 Flatness 調降（p.123）。

</details>

<details>
<summary>❓ Q3：如果顯示介面加上了 HBlank（每行有 20% 時間不傳資料），那 DSC 規格書裡的 RC 公式需要跟著改寫嗎？</summary>

不需要！DSC 演算法本身是用抽象的「像素時間」計時，完全不知道有 HBlank 存在。所以無論是 1、2 還是 4 Slices/Line，或是有多長的 HBlank，**RC 演算法與虛擬緩衝模型通通一模一樣**；真正需要調整的只有外部傳輸排程與解碼端實體 Buffer 的額外緩衝容量（Annex G）。

</details>

---
[← 上一章：Part 4 位元流打包工廠：熵編碼與子串流多工](04_位元流打包工廠_熵編碼與子串流多工.md) ｜ [🏠 回主目錄](README.md) ｜ [下一章：Part 6 解碼端鏡像還原與硬體實作觀點 →](06_解碼端鏡像還原與硬體實作觀點.md)
