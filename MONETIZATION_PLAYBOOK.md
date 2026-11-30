# 《算算日子 SuanSuan》從 0 到持續被動收入：實戰上線與變現手冊

這份手冊專為您整理如何以 **0 元成本** 將本專案部署上線，並把「**網站長尾搜尋流量 ＋ IG／Threads 阿算人設導購**」串接成真正的現金流。

---

## 第一步：5 分鐘免費把網站部署上線（每月 $0 元）

推薦使用 **Cloudflare Pages**（全球速度極快、商業使用也免費、網址簡短好看如 `https://suansuan-tw.pages.dev`）：

1. 前往 [GitHub](https://github.com/) 免費註冊帳號，建立一個新的公開儲存庫（例如命名為 `suansuan-tw`），將本資料夾所有檔案上傳（若未裝 Git，可直接用 GitHub 網頁版 `Upload files` 拖曳上傳）。
2. 前往 [Cloudflare Pages](https://pages.cloudflare.com/) 免費註冊（免綁信用卡即可使用 Pages），點選 **Create a project → Connect to Git** 連結剛才的 `suansuan-tw` 儲存庫。
3. 在建置設定（Build settings）填入：
   - **Build command**：`python scripts/generate_ig_cards.py && python build.py`
   - **Build output directory**：`dist`
4. 按下 **Save and Deploy**，約 20 秒後您的《算算日子》全站 140+ 頁就會正式上線！
   - 您的網站首頁：`https://您的專案名.pages.dev/`
   - 您的 IG Bio 專屬傳送門：`https://您的專案名.pages.dev/links/`
   - 您的 IG 圖卡下載工作台：`https://您的專案名.pages.dev/ig-studio/`

*(備註：若您不想用 Cloudflare，我們也已內建 `.github/workflows/daily_autopilot.yml`，只要在 GitHub 儲存庫的 `Settings → Pages → Source` 選取 **GitHub Actions**，每天早上 08:00 就會自動抓新情報並免費更新網站！)*

---

## 第二步：免費註冊台灣 3 大聯盟分潤平台，替換您的專屬連結

網站已經幫您把高轉換的推薦卡片寫在每一個計算機結果下方了！您只需要去申請屬於您的分潤網址，貼回 [`data/monetization.json`](./data/monetization.json) 裡的 `"url"` 欄位即可：

| 平台名稱 | 必申請高單價／高轉換項目 | 預估單筆分潤 | 申請網址與門檻 |
| :--- | :--- | :--- | :--- |
| **1. 聯盟網 (Affiliates.One)** | 外商／本土銀行信用卡（如滙豐、渣打、星展等）、線上信貸利率比較、理財工具 | 核卡 CPA 約 **NT$500 ～ NT$2,000 / 張** | 免費註冊，填入剛上線的網站與 IG 帳號即可審核 |
| **2. 通路王 (iChannels)** | 數位帳戶開戶專案、momo／家樂福／博客來家庭採買 | 滿 **NT$500** 即可請款入帳台灣銀行帳戶 | 免費註冊，對新手最友善 |
| **3. 蝦皮分潤計畫 (Shopee Affiliate)** | 尿布奶粉箱購、租屋省電循環扇／除濕機、日常衛生紙補貨 | 只要讀者點您的連結進蝦皮買任何東西都有分潤 | 有 IG 或 Threads 帳號即可免費開通 |
| **4. 自己現有的銀行數位帳戶「好友推薦碼」** | 台新 Richart、永豐 DAWHO、將來銀行、LINE Bank 等開戶禮 | 每推薦 1 人開戶直接領 **NT$100 ～ NT$300 現金** | **0 門檻、今天就能馬上放上去！** |

> 💡 **小撇步**：在聯盟網審核通過前，今天就可以先把您自己手邊數位帳戶／信用卡的「**好友推薦連結**」填進 `data/monetization.json`，第一天就具備變現能力！

---

## 第三步：建立 IG `@suansuan.tw` ＋ ManyChat 免費自動私訊漏斗（15 分鐘設定完畢，之後全自動）

1. **開設 IG 專業帳號（Creator / Business Account，完全免費）**：
   - 名稱：`算算日子｜阿算的家庭省錢與補助精算室`
   - 簡介（Bio）：
     ```text
     🧮 幫台灣小家庭把勞健保・租屋育兒補助・房貸省息算清楚！
     👨‍💻 受夠像天書的公文，乾脆自己寫成免費計算機給大家用
     👇 四大一鍵精算機＆3.5%高利活存懶人包傳送門：
     https://您的網址.pages.dev/links/
     ```
2. **用內建工作台 10 秒產出貼文圖卡**：
   - 打開網站 `/ig-studio/`，點擊「**⬇️ 下載 PNG**」即可下載排好版的 **1080×1350 四頁輪播圖卡**，複製底下的貼文文案直接發上 IG（同步勾選自動分享到 Threads，一份工賺兩邊流量！）。
3. **串接 ManyChat 免費版（自動私訊成交引擎）**：
   - 前往 [ManyChat](https://manychat.com/) 免費版連結您的 IG 商業帳號。
   - 新增 Automation：當有人在您的貼文或 Reels 底下留言包含關鍵字 **`薪水`**、**`補助`**、**`育兒`**、**`房貸`** 時：
     1. 自動公開回覆留言：*「阿算已經把一鍵試算機私訊到你的小盒子囉！記得去收信 🧮」*（留言數暴增會觸發 IG 演算法免費推流給幾萬個陌生人！）
     2. 自動私訊傳送對應計算機網址 ＋ 高利活存／神卡推薦連結（文案已每天自動幫您產生在 `dist/social_drafts/latest.md`）。

---

## 第四步：提交 Google Search Console 啟動長期搜尋被動流量

1. 前往 [Google Search Console](https://search.google.com/search-console/) 免費新增您的網站資源。
2. 將驗證碼填入 `data/persona_config.json` 的 `"google_site_verification"` 後重新部署。
3. 在左側選單「**Sitemaps**」輸入 `sitemap.xml` 並提交。Google 就會開始收錄您站內的 **135 個長尾關鍵字試算頁**（如「月薪 45000 實領」、「台中租金補貼 2026」、「1200萬房貸月繳多少」），2～3 個月後每天都會有精準搜尋者自己找上門點擊分潤連結！
4. 等網站累積約 20～30 天自然流量後，即可免費申請 **Google AdSense**，將 `client_id` 填入 `data/monetization.json` 並把 `"enabled"` 改為 `true`，開啟第二筆全自動廣告收入！
