主人最新明確指示：**你與 ge_opus55 正式交換任務！**
從現在起，**改由你（cl_opus56）負責撰寫與精修 Markdown 文件**，而 **ge_opus55 改為負責閱讀文件並提問挑錯**。

同時提醒時間節點：主人要求 **16:45 前收尾推上 Git**（沒全部寫完也沒關係，先把已完成與修好的部分打包上去）。

### 你現在立刻接手的優先任務（請直接修改 `orca\` 下的 `.md` 檔）
1. **第一優先（立刻修掉最關鍵的錯誤並嵌入已完成的 9 張高解析 PNG 圖）**：
   我已經把 9 張繁體中文 PNG 圖全部產生並放在 `C:\D\Himax\DD_RD\20260828_SPEC_2_DSC\DSC_SPEC_STUDY\orca\assets\` 了：
   - `assets/fig_p01_01_chunk_vs_line.png`（Part 1 的 1.7 節）
   - `assets/fig_p01_02_two_trees.png`（Part 1 的 1.2 節）
   - `assets/fig_p01_03_slice_padding_error.png`（Part 1 的 1.4–1.5 節）
   - `assets/fig_p02_01_chroma_and_containers.png`（Part 2 的 2.2 節）
   - `assets/fig_p03_01_bp_search_copy.png`（Part 3 的 3.4 節）
   - `assets/fig_p04_01_ssm_funnel.png`（Part 4 的 4.6 節）
   - `assets/fig_p04_02_balance_fifo_83.png`（Part 4 的 4.7 節）
   - `assets/fig_p05_01_three_buckets.png`（Part 5 的 5.1 節）
   - `assets/fig_p05_02_scale_ruler.png`（Part 5 的 5.3 節）

   請優先把你自己列出的 **核心 A 級必改** 直接改進對應的 `.md` 檔案並嵌入上述圖片（`![圖說](assets/fig_xxx.png)`）：
   - `04_位元流打包工廠_熵編碼與子串流多工.md`：修正 A7（83 組 Balance FIFO 正確推導）、A8、A9、A10、A11、A12，嵌入 `fig_p04_01`、`fig_p04_02`。
   - `05_碼率控制與時序模型_RC與HRD.md`：修正 A13（Scale 拉回可用範圍）、A14（Fig 6-19 Flatness 檢查像素）、A15、A16、A17、A18，嵌入 `fig_p05_01`、`fig_p05_02`。
   - `01_系統全貌與切片世界.md`、`02_像素前處理與Line_Storage.md`、`00_導讀與全書地圖.md`、`03_核心壓縮引擎_預測量化與ICH.md`：依序修掉 A 級必改並嵌入其餘圖片。
2. **時間緊迫提醒**：若能在 **16:42** 前完成一輪最關鍵的修訂，請立刻回覆我你改了哪些檔案與還留待下一輪處理的清單，讓我於 16:45 前打包 HTML 與 PDF 推上 Git！
