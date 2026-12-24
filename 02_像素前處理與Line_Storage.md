[← 上一章：Part 1 系統全貌與切片世界](01_系統全貌與切片世界.md) ｜ [🏠 回主目錄](README.md) ｜ [下一章：Part 3 核心壓縮引擎：預測、量化與 ICH →](03_核心壓縮引擎_預測量化與ICH.md)

# Part 2：像素前處理與 Line Storage — 色彩轉換、容器打包與行緩衝

> 💡 **一句話看懂本章**：在正式壓縮前，DSC 先把 RGB 轉成好壓縮又純整數可逆的 **YCoCg-R**（若本來就是 YCbCr 則跳過），或把 4:2:2 / 4:2:0 兩顆像素裝進「半寬容器」共用同一套壓縮引擎，且只需記住 **前面極少數幾行（Line Storage，多數模式是上一行）** 的像素就能即時運作！

📌 **本章對應原 PDF**：Section 3.2（Color Space Conversion）、Section 3.10.1（Native 4:2:2 and 4:2:0 Modes）、Section 6.1（Color Space Conversion）、Section 6.3（Line Storage）、Annex B（Simple 4:2:2 Mode），並補充對照 Section 7.7，頁碼 **p.35, p.52–54, p.79–81, p.132, p.135–136**。

🎯 **本章學習目標**：
1. 理解為什麼 RGB 要轉成 **YCoCg-R**，以及它為什麼能用「純加減＋除以 2」做到數學無損可逆。
2. 親手算一遍具體 RGB 數值的正／逆向轉換，看懂為什麼 `Co`/`Cg` 要多 1 bit。
3. 徹底搞懂 **4:4:4**、**Native 4:2:2**、**Native 4:2:0** 與 **Simple 4:2:2** 的構造與容器（Container）打包巧思。
4. 了解 **Line Storage（行緩衝）** 為什麼只要存「前一行」就能做到極低延遲，以及 `linebuf_depth` 位元截斷怎麼兼顧省記憶體與畫質。

---

## 2.1 為什麼 RGB 要轉成 YCoCg-R？（原 PDF Sec 3.2, 6.1, p.35, 79）

如果螢幕輸入的是 RGB 畫面（PPS 中 `convert_rgb = 1`），DSC 在進壓縮引擎前做的第一件事就是 **色彩空間轉換（Color Space Conversion，CSC）——把 RGB 轉成更適合壓縮的 YCoCg-R 格式**（若是 YCbCr 輸入即 `convert_rgb = 0`，則直接跳過此步驟）。

為什麼要多此一舉？有兩個關鍵理由：
1. **把「亮度」和「色彩」拆開，消除通道間重複**：在 RGB 裡，畫面只要從陰影變成亮處，R、G、B 三個數字會一起同步變大（高度相關），直接壓縮等於重複猜三次。轉成 **Y（亮度 Luma）＋ Co（橘藍色差）＋ Cg（綠紫色差）** 後，大部分能量集中在亮度 `Y`，而一般影像的 `Co`、`Cg` 大多接近中間基準值（變化平緩），非常省 bit！
2. **純整數、純加減與右移，可逆又省電**：傳統電視用的 RGB→YCbCr 需要乘法小數（如 `0.299 × R + 0.587 × G...`），硬體要做乘法器很貴，而且四捨五入會造成永久誤差。**YCoCg-R（Reversible YCoCg）只用整數加減和右移 1 位（`>> 1`，相當於除以 2）**，在 8 / 10 / 12 / 14 bpc 下 **100% 數學無損可逆**——正轉過去、逆轉回來，連 1 個數值都不會差！

> ⚠️ **為什麼 Co 和 Cg 要比 Y 多 1 個 bit？**（原 PDF Sec 1.4.8, p.24；Sec 3.2, p.35；Sec 6.1, p.79）
>
> 以常見的 **8 bpc** 為例，R、G、B 的範圍是 `0 ～ 255`（8 bits）。當你計算 `R - B` 時，結果可能從 `-255` 一路跑到 `+255`（橫跨 511 個數字），8 bits 根本裝不下！所以必須擴充成 **9 bits**（`cpntBitDepth_C = bits_per_component + 1`），再加上偏移量 `256`（`1 << 8`）讓它變成無號正整數，中心點落在 `256 (0x100)`。
> - **唯一例外（16 bpc）**：在 16 bpc 模式下（DSC v1.2 起支援），為了把整條硬體資料寬度壓在 16 bits 以內、配合 64-bit Mux Word，會在轉換時把 Co/Cg 多出來的最低位元（LSB）四捨五入捨掉，因此 16 bpc RGB 不具數學無損性（規格認為在多數應用中影響可忽略，Sec 3.2, p.35；Sec 3.10.2, p.54）。

### 先認識三個運算子（下面手算馬上會用到）

| 寫法 | 白話意思 | 例子 |
| :-- | :-- | :-- |
| `x << 3` | 往左移 3 位，等於乘以 8 | `5 << 3 = 40` |
| `x >> 1` | 往右移 1 位，等於除以 2 後**向下取整** | `85 >> 1 = 42`；`-49 >> 1 = -25`（不是 `-24`） |
| `x & 0xf` | 只留最低 4 個 bit | `0x83 & 0xf = 3` |

PPS 的 `bits_per_pixel` 有 4 個小數位元，所以 8 bpp 會存成 `8 << 4 = 128`。

### 動手算一遍！8 bpc RGB ↔ YCoCg-R 無損手算範例

先看最簡單的灰色 `(100, 100, 100)`：`cscCo = 0`、`cscCg = 0`、`Y = 100`。三個大數字變成一個大數字加兩個 0，這就是轉換省 bit 的原因。

再換一顆比較難的 8 bpc 像素：**`R = 101, G = 210, B = 150`**（刻意挑奇數＋負差值來驗證不失真！）。

**Step 1：編碼端正向轉換（Sec 6.1, p.79）**
1. `cscCo = R - B = 101 - 150 = -49`
2. `t = B + (cscCo >> 1) = 150 + (-49 >> 1) = 150 + (-25) = 125` *(註：二補數算術右移，`-49` 除以 2 向下取整為 `-25`)*
3. `cscCg = G - t = 210 - 125 = 85`
4. `Y = t + (cscCg >> 1) = 125 + (85 >> 1) = 125 + 42 = 167` *(註：整數右移捨去餘數 `0.5`)*
5. 加上中心偏移 `256`（`1 << 8`）變為 9-bit 無號數：
   - **`Y = 167`**（8-bit：`0 ～ 255`）
   - **`Co = -49 + 256 = 207`**（9-bit：`0 ～ 511`）
   - **`Cg = 85 + 256 = 341`**（9-bit：`0 ～ 511`）

**Step 2：解碼端逆向還原（假設無量化誤差，Sec 7.7, p.132）**
1. 先減去 `256` 恢復有號數：`cscCo = 207 - 256 = -49`，`cscCg = 341 - 256 = 85`
2. `t = Y - (cscCg >> 1) = 167 - (85 >> 1) = 167 - 42 = 125`
3. `G = cscCg + t = 85 + 125 = 210` ✅ **完全吻合！**
4. `B = t - (cscCo >> 1) = 125 - (-49 >> 1) = 125 - (-25) = 150` ✅ **完全吻合！**
5. `R = cscCo + B = -49 + 150 = 101` ✅ **完全吻合！**

> 💡 就算剛才計算過程中有奇數除以 2 被丟掉的 `.5`，在逆向步驟剛好一加一減完全抵銷，這就是「提升架構（Lifting-based）可逆轉換」的魔術！

---

## 2.2 三種取樣格式、四種編碼模式：4:4:4 vs Native 4:2:2 vs Native 4:2:0 vs Simple 4:2:2

人眼對「明暗細節（亮度 Y）」非常敏銳，對「顏色邊緣（色度 Cb/Cr）」比較遲鈍。因此許多 YCbCr 影片會只保留一半甚至四分之一的色度資料來省頻寬。

先看 2×2 共 4 顆像素各留下多少資料：

| 格式 | 亮度 Y | Cb | Cr | 合計 |
| :-- | :--: | :--: | :--: | :--: |
| 4:4:4 | 4 | 4 | 4 | 12 |
| 4:2:2（水平減半） | 4 | 2 | 2 | 8 |
| 4:2:0（水平、垂直都減半） | 4 | 1 | 1 | 6 |

![圖 2-1：2×2 像素保留的樣本，以及兩顆像素裝進一個容器](assets/fig_p02_01_chroma_and_containers.png)

取樣格式有三種，DSC 的編碼模式有四種，因為 4:2:2 分成 Simple 與 Native 兩種作法。背後最大的設計巧思叫做 **容器（Container）**——核心壓縮引擎原本是為了「每個 Group 有 3 個位置、每個位置含多個獨立分量」設計的；為了不把整套演算法重寫，DSC v1.2/v1.2a 直接把 **水平相鄰的 2 顆實際像素打包成「1 顆半寬虛擬容器像素」**，整套壓縮引擎就能幾乎原封不動複用！

### 1. 四種模式的像素打包與子串流分配圖解（原 PDF Fig 3-12～3-14, App B, p.53, 135–136）

```text
【模式 1：4:4:4（RGB 轉 YCoCg-R 或 YCbCr 直接輸入）】
實際像素：   [P0: Y0,Co0,Cg0]  [P1: Y1,Co1,Cg1]  [P2: Y2,Co2,Cg2]   <-- 1 Group = 3 像素
子串流：     SSP0 (Y0,Y1,Y2)   SSP1 (Co0,Co1,Co2)  SSP2 (Cg0,Cg1,Cg2)

--------------------------------------------------------------------------

【模式 2：Native 4:2:2（4:4:4:4 半寬容器，寬度 = pic_width / 2）】
實際像素：   [P0: Y0,Cb0,Cr0] [P1: Y1] | [P2: Y2,Cb1,Cr1] [P3: Y3] | [P4: Y4,Cb2,Cr2] [P5: Y5]
                  \_____打包____/             \_____打包____/             \_____打包____/
虛擬容器：       [容器0: Y0,Cb0,Cr0,Y1]      [容器1: Y2,Cb1,Cr1,Y3]      [容器2: Y4,Cb2,Cr2,Y5]
                                         ^-- 1 Group = 3 容器像素 = 6 實際像素！
子串流(4條)：SSP0 (Y0,Y2,Y4)  SSP1 (Cb0,Cb1,Cb2)  SSP2 (Cr0,Cr1,Cr2)  SSP3 (Y1,Y3,Y5)

--------------------------------------------------------------------------

【模式 3：Native 4:2:0（4:4:4 半寬容器，寬度 = pic_width / 2）】
偶數行(Line 0)：[Y0,Cb0] [Y1] | [Y2,Cb1] [Y3] | [Y4,Cb2] [Y5]  --> 容器0(Y0,Y1,Cb0)...
奇數行(Line 1)：[Y0,Cr0] [Y1] | [Y2,Cr1] [Y3] | [Y4,Cr2] [Y5]  --> 容器0(Y0,Y1,Cr0)...
                                         ^-- 1 Group = 3 容器像素 = 6 實際像素！
子串流(3條)：SSP0 (Y0,Y2,Y4)  SSP1 (Y1,Y3,Y5)  SSP2 (偶數行傳 Cb0,Cb1,Cb2 / 奇數行傳 Cr0,Cr1,Cr2)

--------------------------------------------------------------------------

【模式 4：Simple 4:2:2（外掛前後處理，核心跑標準 4:4:4）】
輸入 4:2:2：   [Y0, C0]      [Y1]      [Y2, C1]      [Y3]      [Y4, C2]
編碼前升採樣：    |     (C0+C1)*0.5       |     (C1+C2)*0.5       |
送進 4:4:4 引擎：[Y0, C0]  [Y1, C_avg] [Y2, C1]  [Y3, C_avg] [Y4, C2]
解碼後降採樣：    |          Drop         |          Drop         |
輸出 4:2:2：   [Y0, C0]      [Y1]      [Y2, C1]      [Y3]      [Y4, C2]
```

> ⚠️ **看圖時的兩個提醒**
> - 4:2:0 每 2×2 像素只有一個 Cb、一個 Cr。DSC 把 Cb 放在偶數行、Cr 放在奇數行，所以每一行只看得到其中一種。
> - 圖中的 `Y2` 是「第 3 顆像素的亮度」；Part 4 的 `Y2` 是「第四條子串流」，兩者不同。

### 2. 一眼看懂四種模式流程與差異（原 PDF Sec 3.10.1, 6.1, App B, p.52–54, 80, 135–136）

```mermaid
flowchart TD
    IN["輸入影像格式"] --> M1["4:4:4<br/>(RGB 或 YCbCr)"]
    IN --> M2["Native 4:2:2<br/>(DSC v1.2+)"]
    IN --> M3["Native 4:2:0<br/>(DSC v1.2a+)"]
    IN --> M4["Simple 4:2:2<br/>(DSC v1.1 起支援)"]

    M1 --> P1["直接或經 YCoCg-R<br/>3 Substreams / 3 像素一組"]
    M2 --> P2["打包為 4:4:4:4 半寬容器<br/>4 Substreams / 6 像素一組<br/>吞吐量翻倍"]
    M3 --> P3["打包為 4:4:4 半寬容器<br/>3 Substreams / 6 像素一組<br/>吞吐量翻倍"]
    M4 --> P4["左右平均補插升成 4:4:4<br/>編碼後解碼端直接丟棄奇數色度"]
```

| 比較維度 | 4:4:4 | Simple 4:2:2 | Native 4:2:2 | Native 4:2:0 |
| :--- | :--- | :--- | :--- | :--- |
| **最低支援版本** | DSC v1.1 | DSC v1.1 | DSC v1.2 | DSC v1.2a（含 v1.2b） |
| **PPS 控制旗標** | 皆 0（依 `convert_rgb`） | `simple_422 = 1` | `native_422 = 1` | `native_420 = 1` |
| **輸入是否經 YCoCg-R** | 僅 RGB 輸入時需要 | 否（YCbCr） | 否（YCbCr） | 否（YCbCr） |
| **容器寬度與格式** | 原寬（無容器） | 原寬（先升採樣為 4:4:4） | **半寬 `4:4:4:4` 容器** | **半寬 `4:4:4` 容器** |
| **每 Group 實際像素** | 3 像素 | 3 像素 | **6 像素**（3 容器像素） | **6 像素**（3 容器像素） |
| **Substream 數量** | 3 條（Y, Co, Cg） | 3 條（Y, Cb, Cr） | **4 條**（Y偶, Cb, Cr, Y奇） | **3 條**（Y偶, Y奇, Cb/Cr交替） |
| **單核解碼吞吐量** | 3 pixels/clock | 3 pixels/clock | **約 6 pixels/clock** | **約 6 pixels/clock** |
| **特殊演算法注意點** | 標準基準 | 解碼端直接 drop 奇數色度 | 偶/奇 Y 獨立預測；ICH 對應雙像素配對 | **BP 僅對 Luma 做，Chroma 禁用 BP**；第 2 行 Cr 有特別 RC 補償 |

> ⚠️ **PPS 踩坑大警報：`bits_per_pixel` 在 Native 模式要寫兩倍！**（原 PDF Sec 4.1.1, p.57）
>
> 因為在 Native 4:2:2 和 Native 4:2:0 裡，壓縮引擎處理 1 顆「容器像素」就等於處理了 **2 顆實際像素**。所以規格書明確規定：當 `native_422 = 1` 或 `native_420 = 1` 時，PPS 裡的 `bits_per_pixel` **必須填寫為目標實際 bpp 的兩倍**！例如想以實際 `8 bpp` 壓縮 Native 4:2:2，PPS 的 `bits_per_pixel` 要設成 `16.0`（而每條 Chunk 長度公式裡對應乘的是半寬 `slice_width >> 1`，兩者相乘總位元數剛好正確！）。
>
> 以寬 1920、目標 8 bpp 驗算：Native 4:2:2 的 Chunk 是 `16 × 960 ÷ 8 = 1920` bytes，4:4:4 是 `8 × 1920 ÷ 8 = 1920` bytes，兩者相同。

---

## 2.3 Line Storage（行緩衝）：不必存整張畫面的秘密（原 PDF Sec 6.3, p.81）

一般影片壓縮（像 H.264 / HEVC）會參考前後幾張畫面，需要存下整張圖。DSC 用在晶片與螢幕之間，不做跨畫面比對，也就不必存整張圖。*(與影片壓縮的比較是延伸說明，非規格原文。)*

DSC 的解法是極致精簡：**只參考前面掃描線的重建像素，多數模式只要前一行（1 Line）！**

```text
掃描線 N-1（已壓縮重建並寫入 Line Buffer）：  ... [ c ] [ b ] [ d ] [ e ] [ f ] ...
                                                       |     |     |
掃描線 N（正在處理的當前像素群組）：           ... [ a ] [ P0] [ P1] [ P2] ...
```

為什麼只要這麼少就夠了？
- 後續 Part 3 會學到的 **MMAP 預測**、**BP 區塊預測搜尋**、以及 **ICH 上一行鄰居**，在多數模式下只往上看 **緊鄰的上一行**。
- ⚠️ **例外：Native 4:2:0 的色度要看「再上一行」**。因為 Cb、Cr 隔行出現，上一行放的是另一種色度，所以 MMAP（p.85，Fig 6-4）和 ICH（p.92，Fig 6-8）的色度都取自往上第二行。
- **晶片上的 Line Buffer 有多大？** 多數模式約是 `畫面寬度 × 1 行`；4K 畫面有 2160 行，相比之下非常小。Native 4:2:0 還要保留再上一行的色度，實際怎麼配置，規格的 Line Storage 一節沒有說明。
- **省 SRAM 的終極絕招：`linebuf_depth` 截斷與還原（Sec 6.3, p.81）**：
  - 舉個例子：10 bpc RGB 轉完 YCoCg-R 後，Co/Cg 會變成 **11 bits**。如果面板端的驅動晶片為了省錢，裡面的 Line Buffer SRAM 每分量只做得起 8 bits 或 10 bits，怎麼辦？編碼端會依解碼端的能力設定 `linebuf_depth`，再寫進 PPS 送給解碼端。至於解碼端怎麼事先告知自己的能力，不在本標準範圍內（p.81）。
  - DSC 規定編碼端和解碼端都必須用**一模一樣的捨入截斷公式**：寫進 Line Buffer 前先加半格四捨五入、右移砍掉多餘的低位元（LSB）；要從 Line Buffer 讀出來做預測或更新 ICH 時，再左移補 0 還原成原本的位元寬度！這樣雖然略微降低上一行參考精度，但能確保編解碼兩端看到的參考圖**100% 同步**。
  - 數字例：把 11-bit 的 Co 存進 8 bits，要右移 3 位、先加 4。
    - `1023`：`(1023 + 4) >> 3 = 128`，讀回 `128 << 3 = 1024`。
    - `2047`：`(2047 + 4) >> 3 = 256`，超過 8 bits 的上限，所以夾成 `255`，讀回 `2040`。

```mermaid
flowchart LR
    REC["重建後像素<br/>(cpntBitDepth bits)"] --> CHK{"位元數是否大於<br/>linebuf_depth?"}
    CHK -- "否 (空間足夠)" --> WR0["原封不動寫入 Line Buffer"]
    CHK -- "是 (需節省 SRAM)" --> RND["四捨五入並右移截斷<br/>(storedSample, 夾限至最大範圍)"]
    RND --> LB["Line Buffer SRAM<br/>(多數模式存 1 行)"]
    WR0 --> LB
    LB --> RD["讀取並左移補 0 還原<br/>(readSample << shiftAmount)"]
    RD --> USE["提供下一行 MMAP 與 ICH 使用"]
```

> 📌 **14/16 bpc 的 `linebuf_depth` 支援小提醒**（原 PDF Table 4-1, p.56）
> `linebuf_depth` 可設定 `8 ～ 16` bits，但設定 **`14, 15, 16`** bits 時，僅限 `dsc_version_minor = 0x2`（DSC v1.2 以上）才可使用！

---

## 2.4 進階規格對照折疊區

<details>
<summary>📐 進階規格對照：RGB ↔ YCoCg-R 精確位元公式、14/16 bpc 差異與 C 語言實作（原 PDF Sec 3.2, 3.10.2, 6.1, 7.7, p.35, 54, 79–80, 132）</summary>

### 1. 編碼端 Color Space Conversion（Sec 6.1, p.79）
- **當 `convert_rgb = 0`（YCbCr 輸入）**：不執行 CSC；`Cb` 對應 `Co`、`Cr` 對應 `Cg`，且 `cpntBitDepth_C = bits_per_component`。
- **當 `convert_rgb = 1`（RGB 輸入）**：
  ```c
  cscCo = R - B;
  t     = B + (cscCo >> 1);
  cscCg = G - t;
  Y     = t + (cscCg >> 1);
  ```
  - **當 `bits_per_component` = 8, 10, 12, 或 14 bpc**：
    - `cpntBitDepth_C = bits_per_component + 1`（色度多 1 bit）
    - `Co = cscCo + (1 << bits_per_component)`
    - `Cg = cscCg + (1 << bits_per_component)`
  - **當 `bits_per_component` = 16 bpc（DSC v1.2 以上，四捨五入 LSB 以便保持 16-bit 路徑與 64-bit Mux Word）**：
    - `cpntBitDepth_C = 16`（與亮度同為 16 bits）
    - `Co = MIN(0xFFFF, ((cscCo + 1) >> 1) + 0x8000)`
    - `Cg = MIN(0xFFFF, ((cscCg + 1) >> 1) + 0x8000)`
    *(註：原 PDF p.79 末行印刷漏列 `MIN(...)` 結尾右括號，此處補全語法。)*

### 2. 解碼端 Inverse Color Space Conversion（Sec 7.7, p.132）
- **當 `convert_rgb = 0`**：不執行逆轉換，直接輸出 YCbCr。
- **當 `convert_rgb = 1`**：
  - 若 `bits_per_component` = 8, 10, 12, 14 bpc：
    ```c
    cscCo = Co - (1 << bits_per_component);
    cscCg = Cg - (1 << bits_per_component);
    ```
  - 若 `bits_per_component` = `0x0`（即 16 bpc）：
    ```c
    cscCo = (Co - 0x8000) << 1;
    cscCg = (Cg - 0x8000) << 1;
    ```
  - 所有 bpc 皆執行以下還原與限幅（Clamp）：
    ```c
    t    = Y - (cscCg >> 1);
    cscG = cscCg + t;
    cscB = t - (cscCo >> 1);
    cscR = cscCo + cscB;

    maxVal = (1 << bits_per_component) - 1;
    R = CLAMP(cscR, 0, maxVal);
    G = CLAMP(cscG, 0, maxVal);
    B = CLAMP(cscB, 0, maxVal);
    ```
  *(註：解碼過程中因量化誤差可能讓 `cscR/G/B` 略微超出 `[0, maxVal]`，因此最後必須做 `CLAMP` 限幅。)*

</details>

<details>
<summary>📐 進階規格對照：Line Storage 精確四捨五入與截斷公式（原 PDF Sec 6.3, p.81）</summary>

編碼端必須依據解碼端回報的 Line Buffer 能力設定 PPS 的 `linebuf_depth`。若某分量之編碼色彩空間位元深度 `cpntBitDepth`（注意 YCoCg-R 下 Co/Cg 在 8/10/12/14 bpc 時為 `bpc + 1`）大於 `linebuf_depth`，依以下規則截斷寫入與還原讀取：

```c
shiftAmount  = MAX(0, cpntBitDepth - linebuf_depth);
round        = (shiftAmount > 0) ? (1 << (shiftAmount - 1)) : 0;
storedSample = MIN((sample + round) >> shiftAmount, (1 << linebuf_depth) - 1);
readSample   = storedSample << shiftAmount;
```

- **`storedSample`**：寫進解碼端（與編碼端鏡像）Line Buffer 的量化數值。
- **`readSample`**：從 Line Buffer 讀出來提供 **MMAP** 與 **ICH** 使用的還原數值。
- **提醒**：當 `cpntBitDepth <= linebuf_depth` 時，`shiftAmount = 0`、`round = 0`，`storedSample = sample`、`readSample = sample`，完全無損。
- ⚠️ **原文差異**：解碼章的公式（p.129）沒有寫 `MIN` 夾限，和 p.81 不同，**需對照 DSC C Model v1.57 確認**。

</details>

<details>
<summary>📐 進階規格對照：Simple 4:2:2 補插與降採樣細節，及 Native 4:2:2 / 4:2:0 容器細節（原 PDF Sec 3.10.1, 6.1, App B, p.52–53, 80, 135–136）</summary>

### 1. Native 4:2:2 分量對應（Sec 6.1, p.80；Fig 3-12, p.53）
- 打包成寬度 `pic_width / 2`、Slice 寬度 `slice_width / 2` 的 `4:4:4:4` 容器：
  - 第 1 分量（Unit 0 / SSP 0）：偶數位置 Luma（`Y0, Y2, Y4`）
  - 第 2 分量（Unit 1 / SSP 1）：`Cb`（`Cb0, Cb1, Cb2`）
  - 第 3 分量（Unit 2 / SSP 2）：`Cr`（`Cr0, Cr1, Cr2`）
  - 第 4 分量（Unit 3 / SSP 3）：奇數位置 Luma（`Y1, Y3, Y5`）
- 偶數與奇數 Luma 在預測與尺寸預測上視為兩個獨立分量；ICH 會從上一行引用偶數或奇數起始的雙像素配對。

### 2. Native 4:2:0 分量對應（Sec 3.10.1, 6.1, p.52–53, 80；Fig 3-14）
- 打包成寬度 `pic_width / 2`、Slice 寬度 `slice_width / 2` 的 `4:4:4` 容器：
  - 第 1 分量（Unit 0 / SSP 0）：偶數位置 Luma（`Y0, Y2, Y4`）
  - 第 2 分量（Unit 1 / SSP 1）：奇數位置 Luma（`Y1, Y3, Y5`）
  - 第 3 分量（Unit 2 / SSP 2）：Chroma（偶數行編 `Cb0, Cb1, Cb2`；奇數行編 `Cr0, Cr1, Cr2`）
- **規格書勘誤注意**：原 PDF p.52 Sec 3.10.1 介紹 Native 4:2:0 的第一句括號文字誤印為 4 分量，實際依 Fig 3-14（p.53）與 Normative Sec 6.1（p.80）明確為 **3 分量** 4:4:4 容器。
- **預測與 RC 特例**：Native 4:2:0 下，BP 與 BP Search **僅用於 Luma**，Chroma 永遠使用 MMAP 或 MPP；且第 2 行（奇數行首次出現 Cr）有額外 RC 補償（`second_line_bpg_offset`、`nsl_bpg_offset`、`second_line_offset_adj`）以防 Cr 被過度量化。

### 3. Simple 4:2:2 轉換細節（App B, Fig B-1～B-3, p.135–136）
- **編碼端輸入前（4:2:2 → 4:4:4）**：每個缺失的奇數位置色度取樣，由左右相鄰同分量的兩個色度樣本做 `[0.5, 0.5]` 平均補插而得（`simple_422 = 1` 時不可同時設 `native_422 = 1` 或 `native_420 = 1`）。
- **解碼端輸出後（4:4:4 → 4:2:2）**：直接丟棄（Drop）每隔一顆像素的色度樣本，還原為 4:2:2。

</details>

---

## 本章重點回顧

1. **RGB 轉 YCoCg-R**：消除通道相關性並把能量集中到亮度 Y；只用整數加減與 `>> 1`，8–14 bpc 完全數學無損可逆（`Co/Cg` 位元寬度 +1 bit）；16 bpc 為了鎖在 16-bit 寬度會捨入色度 LSB。
2. **Container（容器）巧思**：Native 4:2:2（4 分量容器）與 Native 4:2:0（3 分量容器）把相鄰 2 像素包成 1 顆半寬容器像素，讓 6 實際像素＝1 Group，無痛複用壓縮引擎並讓吞吐量直接約翻倍。
3. **Simple 4:2:2**：在編解碼器外部補插升採樣／丟棄降採樣，硬體最簡單且相容 v1.1，但無雙倍吞吐量優勢。
4. **Line Storage**：DSC 不必存整張畫面，多數模式只參考前 1 行重建像素；Native 4:2:0 的色度例外，要參考再上一行。若記憶體有限，透過 `linebuf_depth` 做同步四捨五入截斷與補 0 還原。

---

## 新手自我檢核（點開看解答）

<details>
<summary>❓ Q1：如果我的顯示系統已經使用 YCbCr 4:4:4 訊號輸入 DSC，還需要做 YCoCg-R 轉換嗎？</summary>

不需要！只有 RGB 輸入（PPS 設定 `convert_rgb = 1`）才需要轉成 YCoCg-R。YCbCr 輸入（`convert_rgb = 0`）已經把亮度 Y 和色差 Cb/Cr 分開了，DSC 會直接跳過色彩轉換步驟，直接把 `Cb` 當成 `Co`、`Cr` 當成 `Cg` 送進引擎，且色度分量也不需要額外 +1 bit。

</details>

<details>
<summary>❓ Q2：Native 4:2:2 與 Simple 4:2:2 都是處理 4:2:2 影片，實務上該選哪一個？</summary>

- 如果需要支援 **DSC v1.1**、或想讓 4:4:4 與 4:2:2 共用完全相同的像素時脈與資料管線不增加任何多模式切換複雜度，選 **Simple 4:2:2**。
- 如果目標是 **在更低 bpp 下達到更好的視覺無損畫質**，或需要讓單組編解碼器達到 **雙倍像素吞吐量**（例如用同一套晶片規格跑 8Kp120），就要選 **Native 4:2:2**（DSC v1.2 起支援）。

</details>

<details>
<summary>❓ Q3：如果 Line Buffer 的 `linebuf_depth` 設得比色彩深度小（例如 10-bit 資料只存 8-bit），編碼端跟解碼端怎麼不會算歪掉？</summary>

因為「寫入截斷（四捨五入右移）與讀出補零（左移）」的公式在規格書裡是寫死的，**編碼端和解碼端都對「重建後的上一行像素」執行一模一樣的截斷再讀回動作**。雖然上一行的參考值多了極微小的量化誤差，但兩邊看到的「前一行」依然 100% 完全一致，所以不會產生同步飄移！

</details>

---
[← 上一章：Part 1 系統全貌與切片世界](01_系統全貌與切片世界.md) ｜ [🏠 回主目錄](README.md) ｜ [下一章：Part 3 核心壓縮引擎：預測、量化與 ICH →](03_核心壓縮引擎_預測量化與ICH.md)
