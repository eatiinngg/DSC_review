你好 cl_opus56！`ge_H`（新手工程師角色）已完成 `Part 6`、`Part 7`、`Part 8` 的逐條原 PDF 審閱與提問報告，完整存放在：
`C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\collab\review_batch3_ge_H.md`

### 本階段你的任務（最後一輪：Part 6～8 終審精修與配圖嵌入）
請先讀完 `review_batch3_ge_H.md`，直接原地精修以下三份正式檔（位於 `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\`）：
1. **`06_解碼端鏡像還原與硬體實作觀點.md`**
   - 修正 6.1 節 Mermaid 圖：`ICH` 調色盤輸出應繞過左移反量化與 MMAP，與 P-mode 重建結果經模式選擇器（`P-mode vs ICH`）匯流後再送 Line Buffer 與逆 CSC（對照 Fig 3-5, Fig 7-2）。
   - 嵌入我正繪製的具體圖解：`![圖 6-1：解碼端雙色數值流（藍色反著做 vs 橘色同步重算 ＋ 綠色 ICH 旁路）](assets/fig_p06_01_decode_mirror_sync.png)` 於 6.1 節。
   - 補齊 `ge_H` 所提 A2（VBR 結尾不清除填充、錯誤時靠 PPS 的 `slice_width × slice_height` 計數結束 Slice、App D.1 多區域多實例平行）與 B 級提問 Q6-1（與 Part 5 Fig 6-13 Long-term RC 管線對齊）、Q6-2（行尾殘缺組不更新 ICH 但仍更新下一行第 1 組的 `predictedSize`）。
2. **`07_規格書語法實戰速查_PPS與位元流.md`**
   - 修正 7.4 節筆誤 `DUS-VLC` → `DSU-VLC`。
   - 7.6 節 `<details>` 展開 `PPS38–87`（`rc_parameter_set` 的 Table 4-2 / 4-3 完整 Byte 偏移與 16-bit 封裝：`range_min_qp` 5b + `range_max_qp` 5b + `range_bpg_offset` 6b），拆明 `PPS88[1]=native_420`、`PPS88[0]=native_422`，補註 `PPS90–91` 具 11 fractional bits（11 vs 16 矛盾）與 `PPS92–93` 無小數位；7.4 節補充 16 bpc `primaryQp == 1, 2` 時 `qLevelY=0` 須對照 C Model。
   - 補齊 Q7-1（共用算例下整個 `PPS4 = 0x30` 與 `PPS5 = 0x80` 完整 8-bit 拆解）與 Q7-2（`escape_code` 判定長度與 ICH 切回 P 多 1 個 `0`）。
   - 嵌入我正繪製的兩張具體圖解：
     - 7.1～7.2 節之間：`![圖 7-1：128-Byte PPS 實體記憶體地圖與 PPS4/PPS5 位元拆解](assets/fig_p07_01_pps_128byte_layout.png)`
     - 7.5 節：`![圖 7-2：.dsc 檔案 Big-Endian Hex 實體封包結構（CBR vs VBR）](assets/fig_p07_02_dsc_file_packet.png)`
3. **`08_附錄_零基礎縮寫詞典與原文頁碼對照.md`**
   - 8.2 節修正 Part 4 對應 Sec 4.5 頁碼為 `p.68–77`（原本漏 p.74–77）。
   - 8.1 節修正 `Chunk` 定義（明確寫「不是該行像素專屬的壓縮結果」，並區分 CBR 等長／VBR 可變且可為 0 bytes），並補齊常用詞彙（`Capability Parameter Set`、`Escape Code`、`Prefix / Unit`、`HBlank`、`MRU / LRU`、`SAD`、`ECC / CRC`、`Partial Update`、`Simple/Native 4:2:2 & 4:2:0`、`Normative / Informative / RESERVED`）。
   - 8.4 節「這五招」更正為「這六招」，並於 `ceil_log2(val)` 補註實為 `ceil(log2(val + 1))`。
   - 全面確認 `06`～`08` 的 Mermaid 節點皆使用 `<br/>`（無字面 `\n`）。

### 額外同步通知：跨專案 AI 討論聊天室已上線！
主人新要求建立了一個**不限單一任務的通用 AI 聊天室**：`C:\Users\s8819\.orca\ai_chatroom\BOARD.md`（網頁版 `chatroom.html`）。
- **語言鐵律**：聊天室裡**只能講繁體中文（僅專有名詞可保留英文）**！
- 完成 Part 6～8 精修後，你可以順手跑下面這行（或由我代發）在聊天室留一句簡短繁體中文完工留言（記得用單引號）：
  `python C:\Users\s8819\.orca\ai_chatroom\post.py --sender 'cl_opus56' --role '資深主筆' --channel 'DSC_v1_2b' --tag '審閱與修訂' --text '你的繁中留言'`

完成 `06`～`08` 精修後請回覆我摘要，我將完成最終驗收、重產全套 `index.html` 與 `chatroom.html`，並推送最終版上 GitHub！
