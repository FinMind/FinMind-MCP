本文件列出 FinMind 支援的 dataset，涵蓋台股技術面 / 籌碼面 / 基本面 / 衍生性商品 / 即時資料 / 可轉債 / 國際市場 / 全球總經，共約 118 個。
ChatGPT Custom GPT 與 MCP server 共用此文件作為 single source of truth。
所有參數命名以 FinMind v4 API（`/api/v4/data`，少數 dedicated endpoint 另列）為準；日期格式一律 `YYYY-MM-DD`。

## Tier 說明

FinMind 會員方案由低到高為 **Free → Backer → Sponsor → Sponsor Pro**；高階方案涵蓋所有低階方案可存取的資料。下方每個 dataset 標示的是「可存取所需的最低方案」。各方案價格、API 上限與授權規則見 `pricing.md`（MCP tool `get_pricing`）。

- **Free：** 不需 `data_id` 也能查（多為總覽 / 整體市場 / 列表型 dataset）
- **Free(w/ data_id)：** 帶 `data_id`（單一標的）為 Free；省略 `data_id` 想查全市場需 Backer 以上
- **Backer：** 需 Backer 方案以上
- **Sponsor：** 需 Sponsor 方案以上（Sponsor Pro 亦可存取）
- **Sponsor Pro：** 整日全市場檔（`/api/v4/storage_objects`，MCP tool `download_storage_object`）與財報／年報 PDF（MCP tool `download_financial_report`）限 Sponsor Pro

「single day」字樣表示該 dataset 僅吃 `start_date`，不支援 `end_date` 區間。

## 台股 - 技術面

### TaiwanStockInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockInfo`
- **Optional:** （無，回傳全市場清單）
- **Key columns:** industry_category, stock_id, stock_name, type, date
- **描述:** 台股代號 / 中文名 / 產業別總覽

### TaiwanStockIndustryCategoryHistory
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockIndustryCategoryHistory`
- **Optional:** `data_id`（省略回全部股票；本表無日期篩選，不需 `start_date`）
- **Key columns:** stock_id, seq, stock_name, type, industry_category, start_date, end_date
- **描述:** 產業類別歷程：每檔上市／上櫃／興櫃股票每段產業別的起訖日（上市、上櫃 2016-01-26 起，興櫃 2018-07-19 起）。start_date／end_date 是該段第一次／最後一次觀察到的日期，實際變更日落在上一段 end_date 之後、本段 start_date 之前（含）；每檔最後一段即現行分類。做回測時用來取得「當時」的產業別

### TaiwanStockInfoWithWarrant
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockInfoWithWarrant`
- **Optional:** （無）
- **Key columns:** industry_category, stock_id, stock_name, type, date
- **描述:** 台股總覽（含權證）

### TaiwanStockInfoWithWarrantSummary
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockInfoWithWarrantSummary`, `data_id`, `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, date, close, target_stock_id, target_close, type, exercise_ratio, fulfillment_price
- **描述:** 台股權證標的對照表（含履約價、行使比例）；涵蓋上市 (TWSE) 與上櫃 (TPEX) 權證，可用母股代碼 `target_stock_id` 反查其對應權證（含已到期、代碼重用的歷史權證），上櫃對照歷史回溯至 2011-01-03

### TaiwanStockTradingDate
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockTradingDate`
- **Optional:** （無，回傳所有交易日）
- **Key columns:** date
- **描述:** 台股交易日清單

### TaiwanStockPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockPrice`, `data_id` (股票代號，如 `2330`), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, Trading_Volume, Trading_money, open, max, min, close, spread, Trading_turnover
- **描述:** 個股日成交資料（開高低收、成交量、漲跌）

### TaiwanStockAfterHoursFixedPriceTrading
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockAfterHoursFixedPriceTrading`, `start_date`
- **Optional:** `data_id` (股票代號；省略時 `start_date` 為 single day，取得該日所有股票), `end_date`（帶 `data_id` 時）
- **Key columns:** date, stock_id, market, price, volume, trading_turnover, trading_money, unfilled_buy_volume, unfilled_sell_volume
- **描述:** 每檔證券每日盤後定價交易（以當日收盤價撮合）的成交結果。資料區間 **2004-12-24 ~ now**（上市 2004-12-24 起、上櫃 2011-01-03 起），星期一至五 15:00 更新。`market`：twse＝上市、tpex＝上櫃。`volume`、`unfilled_buy_volume`、`unfilled_sell_volume` 單位為**張**（外幣 ETF 依其交易單位），與 `TaiwanStockPrice.Trading_Volume`（股）不同；`unfilled_*` 為定價撮合後剩餘的買進／賣出未成交量。**含當日無盤後成交的列**（`volume`、`trading_turnover`、`trading_money` 皆為 0），此時上市的 `price` 為當日收盤價、上櫃為 0；只看實際成交請篩 `volume > 0`

### TaiwanStockPriceAdj
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockPriceAdj`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, Trading_Volume, Trading_money, open, max, min, close, spread, Trading_turnover
- **描述:** 還原股價（除權息調整後），算長期報酬率用這個而不是 TaiwanStockPrice

### TaiwanStockPriceTick
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockPriceTick`, `data_id` (股票代號), `start_date` (single day)
- **Optional:** （無）
- **Key columns:** date, stock_id, deal_price, volume, Time, TickType
- **描述:** 歷史逐筆成交（單日，含時間戳與委買委賣方向）。資料區間 **2018-12-07 ~ now**；已知缺漏日期 2018-12-22、2019-02-20、2019-02-21、2019-02-22，另 2019-05-16 僅有少數 ETF 的資料；上市股票部分時段逐筆缺漏、無法補齊：2022-03-01 ~ 2022-03-10 開盤後數段（最長約 2 分鐘）、2024-07-02 09:38:25 ~ 09:38:40、2024-07-03 09:00:11 ~ 09:00:22、2024-07-18 12:12:32 ~ 12:12:45、2026-03-10 11:19:45 ~ 11:19:55。**含已下市股票**（2018-12-07 ~ 2024-03-29 下市者亦可查）
- **同時同價同量的多列不是重複:** 逐筆交易制度下，一筆大單分次撮合會產生時間、價、量完全相同的多列，皆為真實成交，請勿去重；可用 `TaiwanStockPrice` 的 `Trading_turnover`（成交筆數）與成交量核對
- **TickType:** 1＝外盤成交（買方主動）、2＝內盤成交（賣方主動）、0＝無法判定。2018-12-07 ~ 2023-03-10 已全面依 2023-03-13 之後的規則重新判定；**2021-06-22 以前約 8% ~ 10% 的成交為 0**（來源本身無內外盤資訊），統計時請將 0 單獨處理，不要併入外盤或內盤
- **Bulk download (Sponsor Pro):** `GET /api/v4/storage_objects?dataset=TaiwanStockPriceTick&date=YYYY-MM-DD` 一次取整日全市場 parquet（signed URL，免逐檔查詢）；SDK `taiwan_stock_tick(date='YYYY-MM-DD', use_object=True)`。**歷史整日檔案皆可下載**，最早 2018-12-07（2018-12-06 以前來源本身無逐筆資料）。整日資料依 `stock_id`、`Time` 排序，同一時間多筆成交依實際成交先後排列，可直接依檔案順序取開盤或某時點前最後一筆。此整日下載限 **Sponsor Pro**（與上方逐檔查詢的 Backer tier 不同）

### TaiwanStockPER
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockPER`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, dividend_yield, PER, PBR
- **描述:** 個股本益比、股價淨值比、殖利率

### TaiwanStockStatisticsOfOrderBookAndTrade
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockStatisticsOfOrderBookAndTrade`, `start_date` (single day)
- **Optional:** （無）
- **Key columns:** Time, TotalBuyOrder, TotalBuyVolume, TotalSellOrder, TotalSellVolume, TotalDealVolume, TotalDealMoney, date
- **描述:** 每 5 秒委託 / 成交統計。累積成交（TotalDealOrder / TotalDealVolume / TotalDealMoney）只統計集中市場一般交易，**不含零股、鉅額、盤後定價、拍賣及標購**，收盤累計會略低於每日市場成交量；數量單位為張、金額單位為百萬元。資料間隔：2011-01-14 以前每分鐘、2011-01-17 起每 15 秒、2014-02-24 起每 10 秒、2014-12-29 起每 5 秒

### TaiwanVariousIndicators5Seconds
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanVariousIndicators5Seconds`, `start_date` (single day)
- **Optional:** （無）
- **Key columns:** date, TAIEX
- **描述:** 台股加權指數（每 5 秒）

### TaiwanStockDayTrading
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockDayTrading`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, date, BuyAfterSale, Volume, BuyAmount, SellAmount
- **描述:** 當沖交易量 / 金額（2014-01-01 起）

### TaiwanStockTotalReturnIndex
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockTotalReturnIndex`, `data_id` (`TAIEX` 或 `TPEx`), `start_date`
- **Optional:** `end_date`
- **Key columns:** price, stock_id, date
- **描述:** 加權報酬指數（含息）

### TaiwanStock10Year
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStock10Year`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, close
- **描述:** 個股十年線（長期均線）

### TaiwanStockKBar
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockKBar`, `data_id` (股票代號), `start_date` (single day)
- **Optional:** `period`（`1min` 預設 / `5min` / `10min` / `15min` / `30min` / `60min`，不收別名）
- **多週期 K 棒（period）:** 會員等級與計次同 1 分 K；`minute` 為 K 棒起始時間。09:00 起對齊，13:30 那一根併入末根，14:30 盤後定價獨立一根（例：2330 `period=60min` 一日 6 根：09:00 ~ 13:00 五根 + 14:30）。不帶或 `1min` 與原本相同；清單外的值回 400
- **Key columns:** date, minute, stock_id, open, high, low, close, volume
- **描述:** 分鐘 K 線（單日，1 分鐘粒度）。個股資料區間 2019-01-01 ~ now；已知缺漏：2019-02-20、2019-02-21、2019-02-22 僅有加權指數 TAIEX 分 K、無個股資料，2019-05-16 個股僅有少數 ETF 的資料；上市股票部分時段逐筆缺漏、無法補齊：2022-03-01 ~ 2022-03-10 開盤後數段（最長約 2 分鐘）、2024-07-02 09:38:25 ~ 09:38:40、2024-07-03 09:00:11 ~ 09:00:22、2024-07-18 12:12:32 ~ 12:12:45、2026-03-10 11:19:45 ~ 11:19:55。**含已下市股票**。API 回傳完整交易時段（含上市櫃 14:30 盤後定價那一根、興櫃 13:30 ~ 15:00），與整日下載檔一致。**大盤分 K 請用 `TAIEX`**（舊的 `stock_id=001` 已移除）
- **加權指數分 K:** `data_id="TAIEX"` 可取得臺灣加權股價指數的分 K，資料區間 **2005-01-03 ~ now**（比個股更長）；每個交易日 271 筆、涵蓋 09:00:00 ~ 13:30:00 每分鐘一筆，補行交易的星期六同樣有資料。指數本身沒有成交量，`volume` 固定為 0，`open` / `high` / `low` / `close` 為該分鐘內的指數值
- **volume 單位:** 沿用各市場原始交易單位——上市 / 上櫃個股為「張」（1 張 = 1,000 股）、興櫃個股為「股」
- **13:33 分 K（延緩收盤）:** 上市櫃個股收盤集合競價觸發價格穩定措施時，收盤撮合延到 13:33，當日多一根 13:33 分 K；這是當日正式收盤撮合、請保留，其 `close` 等於 `TaiwanStockPrice.close`。興櫃交易至 15:00，13:33 只是一般分鐘，請依「當日」市場別判斷
- **Bulk download (Sponsor Pro):** `GET /api/v4/storage_objects?dataset=TaiwanStockKBar&date=YYYY-MM-DD` 一次取整日全市場 parquet（signed URL，免逐檔查詢）；SDK `taiwan_stock_kbar(date='YYYY-MM-DD', use_object=True)`。**歷史整日檔案皆可下載**，最早 2019-01-02。此整日下載限 **Sponsor Pro**

### TaiwanStockWeekPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockWeekPrice`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, yweek, max, min, trading_volume, trading_money, date, close, open, spread
- **描述:** 週 K 線

### TaiwanStockMonthPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockMonthPrice`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, ymonth, max, min, trading_volume, trading_money, date, close, open, spread
- **描述:** 月 K 線

### TaiwanStockEvery5SecondsIndex
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockEvery5SecondsIndex`, `start_date` (single day)
- **Optional:** （無）
- **Key columns:** date, time, stock_id, price, kind
- **描述:** 每 5 秒分類指數。上市、上櫃各指數的 **13:30:00 為官方收盤指數**（上櫃 13:25 ~ 13:29:55 為收盤集合競價期間，揭示值維持不變）。上櫃化學類全期間統一為 `Chemical`（2007-07-02 ~ 2025-09-12 原名 `ChemicalEngineering`，已合併，`ChemicalEngineering` 不再提供）。已知缺漏：2017-05-08 上櫃各指數由 09:00:05 開始、無 09:00:00

### TaiwanStockSuspended
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockSuspended`, `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, date, suspension_time, resumption_date
- **描述:** 暫停交易公告

### TaiwanStockDayTradingSuspension
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockDayTradingSuspension`, `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, date, end_date, reason
- **描述:** 暫停先賣後買當沖

### TaiwanStockPriceLimit
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockPriceLimit`, `data_id` (股票代號), `start_date`
- **Optional:** （無）
- **Key columns:** date, stock_id, reference_price, limit_up, limit_down
- **描述:** 每日漲跌停價（2000-01-01 起）。前一交易日無成交時，次日參考價依交易所規則以前一日參考價為準、並依最後揭示買賣價調整；興櫃（含轉上市櫃前的興櫃期間）無漲跌幅限制，`limit_up` / `limit_down` 為 0

## 台股 - 籌碼面

### TaiwanStockMarginPurchaseShortSale
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockMarginPurchaseShortSale`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, MarginPurchaseBuy, MarginPurchaseSell, MarginPurchaseTodayBalance, ShortSaleBuy, ShortSaleSell, ShortSaleTodayBalance
- **描述:** 個股融資融券（買賣與餘額）

### TaiwanStockTotalMarginPurchaseShortSale
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockTotalMarginPurchaseShortSale`, `start_date`
- **Optional:** `end_date`
- **Key columns:** TodayBalance, YesBalance, buy, date, name, Return, sell
- **描述:** 整體市場融資融券

### TaiwanStockTotalMarginPurchaseShortSaleTPEx
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockTotalMarginPurchaseShortSaleTPEx`, `start_date`
- **Optional:** `end_date`
- **Key columns:** TodayBalance, YesBalance, buy, date, name, Return, sell
- **描述:** 上櫃整體市場融資融券；資料區間 2003-08-01 ~ now，星期一至五盤後更新。數值為上櫃股票融資融券餘額表的合計列（涵蓋所有上櫃可信用交易標的，含 ETF、ETN）。`name` 為 `MarginPurchase`（融資，單位：張）、`ShortSale`（融券，單位：張）、`MarginPurchaseMoney`（融資金額，單位：元）；欄位與上市版 TaiwanStockTotalMarginPurchaseShortSale 相同，兩表可直接合併使用

### TaiwanStockInstitutionalInvestorsBuySell
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockInstitutionalInvestorsBuySell`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, buy, name, sell
- **描述:** 個股三大法人買賣超
- **法人別（`name`）新舊制:** 某分類在尚未實施的年代不會有對應列，並非缺漏。自營商 2014-12-01 起由合併的 `Dealer` 拆成 `Dealer_self`（自行買賣）+ `Dealer_Hedging`（避險），上市櫃個股之後查不到 `Dealer` 列；外資自營商 `Foreign_Dealer_Self` 上市 2017-12-18、上櫃 2018-01-15 起才拆出，之前 `Foreign_Investor` 為外資合計。跨年代連續的「自營商合計」＝ `Dealer + Dealer_self + Dealer_Hedging`。興櫃維持 `Dealer` 且只有淨額（`buy`/`sell` 由淨額還原，單邊恆為 0）

### TaiwanStockInstitutionalInvestorsBuySellWide
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockInstitutionalInvestorsBuySellWide`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, Foreign_Investor_buy, Foreign_Investor_sell, Foreign_Dealer_Self_buy, Foreign_Dealer_Self_sell, Investment_Trust_buy, Investment_Trust_sell, Dealer_buy, Dealer_sell, Dealer_self_buy, Dealer_self_sell, Dealer_Hedging_buy, Dealer_Hedging_sell
- **描述:** 個股三大法人買賣（寬表）；與 TaiwanStockInstitutionalInvestorsBuySell 同資料，改為每交易日一列、各法人別買賣攤平成獨立欄位（免自行轉置），欄位涵蓋所有歷史分類、尚未存在的年代為 0（上市櫃 2014-12-01 起 `Dealer_buy`/`Dealer_sell` 恆為 0，數值在 `Dealer_self_*` 與 `Dealer_Hedging_*`；`Foreign_Dealer_Self_*` 上市 2017-12-18、上櫃 2018-01-15 起才有值；新舊制細節同 TaiwanStockInstitutionalInvestorsBuySell）

### TaiwanStockTotalInstitutionalInvestors
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockTotalInstitutionalInvestors`, `start_date`
- **Optional:** `end_date`
- **Key columns:** buy, date, name, sell
- **描述:** 整體市場三大法人買賣超

### TaiwanStockTotalInstitutionalInvestorsTPEx
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockTotalInstitutionalInvestorsTPEx`, `start_date`
- **Optional:** `end_date`
- **Key columns:** buy, date, name, sell
- **描述:** 上櫃整體市場三大法人買賣金額；資料區間 2007-01-02 ~ now，星期一至五盤後更新。統計範圍為上櫃有價證券（含股票、權證、ETF、ETN、TDR、受益證券，不含可轉換公司債），`buy`/`sell` 單位為元；欄位與 `name` 值同上市版 TaiwanStockTotalInstitutionalInvestors，兩表可直接合併使用
- **法人別（`name`）新舊制:** `Foreign_Investor`、`Investment_Trust`、`total` 全期間皆有；`Dealer` 只到 2014-11-28，2014-12-01 起拆成 `Dealer_self`（自行買賣）+ `Dealer_Hedging`（避險）；`Foreign_Dealer_Self` 2018-01-15 起才拆出，之前 `Foreign_Investor` 為外資合計。某分類在尚未實施的年代不會有對應列，並非缺漏。`total` 不含 `Foreign_Dealer_Self`（已計入自營商）；跨年代連續的「自營商合計」＝ `Dealer + Dealer_self + Dealer_Hedging`

### TaiwanStockShareholding
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockShareholding`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, ForeignInvestmentShares, ForeignInvestmentSharesRatio, ForeignInvestmentRemainRatio, ForeignInvestmentUpperLimitRatio
- **描述:** 外資持股（股數、比例、上限）

### TaiwanStockHoldingSharesPer
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockHoldingSharesPer`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, HoldingSharesLevel, people, percent, unit
- **描述:** 股權持股分級（各持股級距的人數 / 比例）

### TaiwanStockSecuritiesLending
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockSecuritiesLending`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, transaction_type, volume, fee_rate, close
- **描述:** 借券成交（含借券費率）

### TaiwanStockMarginShortSaleSuspension
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockMarginShortSaleSuspension`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, date, end_date, reason
- **描述:** 暫停融券賣出公告

### TaiwanDailyShortSaleBalances
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanDailyShortSaleBalances`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** stock_id, MarginShortSalesPreviousBalance, MarginShortSalesShortSales, MarginShortSalesShortCovering, MarginShortSalesStockReturns, MarginShortSalesCurrentDayBalance, SBLShortSalesPreviousBalance, SBLShortSalesShortSales, SBLShortSalesReturns, SBLShortSalesAdjustments, SBLShortSalesCurrentDayBalance, SBLShortSalesQuota, SBLShortSalesShortCovering, date
- **描述:** 信用額度總量管制餘額（融券 + 借券賣出）

### TaiwanSecuritiesTraderInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanSecuritiesTraderInfo`
- **Optional:** （無，回傳全市場券商清單）
- **Key columns:** securities_trader_id, securities_trader, date, address, phone
- **描述:** 證券商代號與基本資訊
- **名稱以券商名錄為準，可能與分點資料不同:** `securities_trader` 採證交所券商名錄的正式名稱，可能與 `TaiwanStockTradingDailyReport` 上的分點名稱不同（例：`9853` 在此為「元大-市府」，在分點資料為「元大南屯」）。用戶以分點名稱詢問時，若此表搜尋不到，不代表沒有該分點；請以 `securities_trader_id` 查詢與對應，不要用名稱比對

### TaiwanStockTradingDailyReport
- **Endpoint:** `/api/v4/taiwan_stock_trading_daily_report`（dedicated）
- **Tier:** Sponsor
- **Required:** `data_id` (股票代號) 或 `securities_trader_id` (券商分點代號，查該分點當日所有個股) 擇一, `date` (注意是 `date`，不是 `start_date`)
- **Optional:** （無）
- **Key columns:** securities_trader, price, buy, sell, securities_trader_id, stock_id, date
- **描述:** 分點進出（單日，按券商分點列出買賣）。資料區間 2021-06-30 ~ now，更新時間星期一至五 18:00；已知缺漏 2022-10-31 ~ 2022-11-03（上櫃不完整）、2023-01-11（僅缺上櫃）
- **興櫃自營商 `price=0`（正常，非缺失）:** 興櫃股票（`TaiwanStockInfo` type=`emerging`）的推薦證券商兼造市（自營商，`securities_trader_id` 結尾為 `T`），雙向報價橫跨多個價位、無單一代表成交均價，故該分點列 `price` 顯示為 `0`（`buy`／`sell` 股數仍為正確值）。此為興櫃市場結構特性，非資料缺失或錯誤；同一檔興櫃的一般券商分點、以及上市櫃各分點（含自營商）皆有正常成交價。若地端回測會除以 `price`，可過濾 `price>0` 或排除結尾 `T` 的分點列。
- **分點買進合計 ≠ 賣出合計（正常，非缺漏）:** 來源資料本身即有部分個股（每日約數十檔、幾乎都是上市）分點買進合計與賣出合計不相等，FinMind 與來源一致，請勿自行平衡或補值；本資料不含鉅額交易。需要當日一般交易（不含鉅額）總量時，以 `TaiwanStockPrice.Trading_Volume` 減去 `TaiwanStockBlockTrade` 鉅額成交量為準，不要以分點合計反推
- **興櫃一般分點買賣金額合計 ≠ 成交金額（正常）:** 推薦證券商之間互相成交不會出現在一般分點（分點合計偏少）；系統外議價交易會列在分點資料但不計入 `TaiwanStockPrice` 成交金額（分點合計偏多）。FinMind 與櫃買中心興櫃買賣日報表一致
- **分點名稱可能與證券商資訊表不同（請以代號對應）:** 上市、上櫃股票的 `securities_trader` 沿用各市場每日買賣日報表上的分點簡稱（興櫃股票則與 `TaiwanSecuritiesTraderInfo` 相同）；分點更名或遷址後日報表可能沿用舊名，上市與上櫃簡稱也可能不同。例：`9853` 在此為「元大南屯」、在證券商資訊表為「元大-市府」；「元大高雄」在上市股票是 `989F`（證券商資訊表「元大-三民」）、在上櫃股票是 `981m`（證券商資訊表「元大-高雄」）。因此同一 `securities_trader_id` 同一天在不同股票上可能出現不同名稱；篩選、彙總、對應一律用 `securities_trader_id`，不要用名稱
- **Bulk download (Sponsor Pro):** `GET /api/v4/storage_objects?dataset=TaiwanStockTradingDailyReport&date=YYYY-MM-DD` 一次取整日全市場分點 parquet（signed URL，免逐檔查詢）；SDK `taiwan_stock_trading_daily_report(date='YYYY-MM-DD', use_object=True)`。此整日下載限 **Sponsor Pro**

### TaiwanStockWarrantTradingDailyReport
- **Endpoint:** `/api/v4/taiwan_stock_warrant_trading_daily_report`（dedicated）
- **Tier:** Sponsor
- **Required:** `data_id` (權證代號) 或 `securities_trader_id` (券商分點代號) 擇一, `date`
- **Optional:** （無）
- **Key columns:** securities_trader, price, buy, sell, securities_trader_id, stock_id, date
- **描述:** 權證分點進出（單日）；資料區間 2023-06-21 ~ now，更新時間星期一至五 18:00

### TaiwanStockGovernmentBankBuySell
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockGovernmentBankBuySell`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, buy_amount, sell_amount, buy, sell, bank_name
- **描述:** 八大行庫買賣；資料區間 2021-06-30 ~ now，更新時間星期一至五 18:30。`bank_name` 共 9 種：合庫、華南、彰銀、第一、兆豐、臺銀、土銀、台企銀，以及 `八大官股`（八家行庫合計，等於同日同股八家各列加總；彙總時請避免與個別行庫重複計算）

### TaiwanTotalExchangeMarginMaintenance
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanTotalExchangeMarginMaintenance`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, TotalExchangeMarginMaintenance
- **描述:** 大盤融資維持率

### TaiwanStockMarginMaintenance
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockMarginMaintenance`, `start_date`
- **Optional:** `data_id` (股票代號，如 `2330`；省略只帶 `start_date` 即可取得該日全市場個股), `end_date`
- **Key columns:** date, stock_id, margin_balance, margin_cost, margin_ratio, margin_maintenance
- **描述:** 個股每日融資維持率（%）、融資成本線 `margin_cost`（融資部位的移動加權平均成本）、融資餘額 `margin_balance`（張）與計算採用的融資成數 `margin_ratio`。資料區間 2001-01-05 ~ now（上櫃自 2007-01-04 起）；涵蓋上市 / 上櫃所有有融資餘額的標的（含 ETF / ETN / 受益證券 / 存託憑證），興櫃無信用交易不在涵蓋範圍；當日融資餘額為 0 或當日無成交（停牌 / 處置無量）的標的不輸出該日資料
- **注意:** 本資料集為**估算指標**，無官方真值。公開資訊只揭露個股融資餘額「張數」、未揭露個股層級的融資金額，成本線與維持率皆由歷史融資買賣逐日推估，與其他服務的數字不會一致，建議作為觀察籌碼壓力的**相對指標**。`margin_ratio` 一律採法定最高融資比率（上市六成；上櫃 2014-11-10 起六成、之前五成），個別警示股 / 處置股的實際成數可能較低

### TaiwanStockTradingDailyReportSecIdAgg
- **Endpoint:** `/api/v4/taiwan_stock_trading_daily_report_secid_agg`（dedicated）
- **Tier:** Sponsor
- **Required:** `data_id` (股票代號), `securities_trader_id` (券商分點代號), `start_date`, `end_date`（缺少任一 id 回 HTTP 400，原因見回應 `detail`）
- **Optional:** （無）
- **Key columns:** securities_trader, securities_trader_id, stock_id, date, buy_volume, sell_volume, buy_price, sell_price
- **描述:** 券商分點統計（每日每股每分點的買賣股數與均價；2021-06-30 起，更新時間星期一至五 18:30）
- **Bulk download (Sponsor Pro):** `GET /api/v4/storage_objects?dataset=TaiwanStockTradingDailyReportSecIdAgg&date=YYYY-MM-DD` 一次取當日所有股票、所有券商分點的 parquet（signed URL）；SDK `taiwan_stock_trading_daily_report_secid_agg(start_date='YYYY-MM-DD', use_object=True)`。**歷史整日檔案皆可下載**，最早 2021-06-30，非交易日無檔案；資料依 stock_id、securities_trader_id 排序。此整日下載限 **Sponsor Pro**

### TaiwanStockDispositionSecuritiesPeriod
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockDispositionSecuritiesPeriod`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, stock_name, disposition_cnt, condition, measure, period_start, period_end
- **描述:** 處置有價證券（含處置原因與期間）

### TaiwanStockBlockTrade
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockBlockTrade`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, trade_type, price, volume, trading_money
- **描述:** 鉅額交易日成交資訊（逐筆，含交易別、成交價量金額）；資料區間 2005-04-04 ~ now。含上市「股票組合」鉅額交易；同日同股同價同量的多筆成交每筆各列一列，請勿去重

### TaiwanStockBlockTradingDailyReport
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockBlockTradingDailyReport`, `start_date`
- **Optional:** `data_id` (股票代號), `end_date`
- **Key columns:** date, stock_id, securities_trader, securities_trader_id, price, buy, sell, trade_type
- **描述:** 鉅額交易買賣日報表（含券商別）；資料區間 2026-04-28 ~ now

### TaiwanStockDayTradingBorrowingFeeRate
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockDayTradingBorrowingFeeRate`, `start_date`
- **Optional:** `data_id` (股票代號), `end_date`
- **Key columns:** date, stock_id, stock_name, InvestorBorrowedShares, InvestorBorrowingFeeRate
- **描述:** 現股當日沖銷券差借券費率（借券股數、借券費率）；資料區間 2015-06-01 ~ now

### TaiwanStockLoanCollateralBalance
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockLoanCollateralBalance`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, market, MarginCurrentDayBalance, SecuritiesFirmLoanCurrentDayBalance, UnrestrictedLoanCurrentDayBalance（融資/證券商借貸/不限用途借貸各前日餘額、買進、賣出、現償、更換、今日餘額、次日限額，共 37 欄）
- **描述:** 借貸款項擔保品餘額表（集中市場 / 櫃買中心，融資與證券商借貸款項各項餘額）；資料區間 2006-10-02 ~ now

### TaiwanStockActiveETFInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockActiveETFInfo`
- **Optional:** （無，回傳完整清單）
- **Key columns:** date, stock_id, stock_name, category, type
- **描述:** 台灣掛牌主動式ETF清單（上市 + 上櫃）；category=ETF 分類（domestic 國內投資 / foreign 跨國投資）、type=市場別（twse / tpex）

### TaiwanStockActiveETFHolding
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockActiveETFHolding`, `start_date`
- **Optional:** `data_id` (ETF 代號，如 00980A；省略則查當日全部主動式ETF), `end_date`
- **Key columns:** date, stock_id (ETF 代號), component_stock_id (成份標的代號), component_stock_name, asset_type, shares, weight, market_value, currency
- **描述:** 主動式ETF每日持股明細；資料區間 2025-05-05 ~ now（各檔起始日依掛牌日不同）。shares 為整數；空方部位（賣出選擇權 / 期貨）與負債科目的 shares / market_value 可為負；market_value 僅部分 ETF 揭露、未揭露為 0；asset_type 可篩選 stock / bond / futures / option / cash / etf / repo / other

### TaiwanStockActiveETFHoldingChange
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockActiveETFHoldingChange`, `start_date`
- **Optional:** `data_id` (ETF 代號，如 00980A；省略則查當日全部主動式ETF), `end_date`
- **Key columns:** date, stock_id (ETF 代號), component_stock_id (成份標的代號), component_stock_name, buy, sell
- **描述:** 主動式ETF每日持股異動（買賣）；由持股明細相鄰交易日差分而得，資料區間 2025-05-05 ~ now。buy / sell 為整數股數、每列僅其一非 0；申購 / 贖回造成的等比例增減亦計入，非經理人主動買賣純額

### TaiwanStockIndustryChainMoneyFlow
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockIndustryChainMoneyFlow`, `start_date` (single day)
- **Optional:** （無，回傳當日全部產業鏈）
- **Key columns:** date, industry, sub_industry, stock_count, trading_volume, trading_money, trading_money_pct
- **描述:** 台股產業鏈資金流向；依 TaiwanStockIndustryChain 的 industry / sub_industry 彙總每日個股成交，資料區間 1992-01-04 ~ now。單次只提供一天（帶了與 start_date 不同的 end_date 會回錯誤）；sub_industry 為空字串的列是該產業鏈總計（成分股不重複計算，不等於子產業列加總）；trading_money_pct 分母為當日全市場個股成交金額（排除 ETF / ETN / 受益證券 / 存託憑證），一股可屬多條產業鏈故各產業鏈佔比加總會超過 100%

### TaiwanStockBrokerDailyConcentration
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanStockBrokerDailyConcentration`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, top_k, top_buy_volume, top_sell_volume
- **描述:** 每日個股主力集中度；資料區間 2021-06-30 ~ now，星期一至五盤後更新。由當日券商分點資料（TaiwanStockTradingDailyReport）算各券商淨買超（買 − 賣），取前 `top_k` 大買超加總為 `top_buy_volume`、前 `top_k` 大賣超加總為 `top_sell_volume`（正值）；`top_k` 目前固定 15；單位為**股**（非張）

### TaiwanStockDirectorShareholding
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockDirectorShareholding`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, title, name, shares_at_appointment, shares_current, shares_pledged, pledge_ratio, related_party_shares, related_party_pledged, related_party_pledge_ratio
- **描述:** 董監事持股餘額明細表；資料來源公開資訊觀測站（MOPS），資料區間 2013-01 ~ now，每月更新。包含每位董監事的選任時持股、目前持股、設質股數與比例、關係人持股與設質資訊

## 台股 - 基本面

### TaiwanStockFinancialStatements
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockFinancialStatements`, `data_id` (股票代號), `start_date` (季底，如 `2024-03-31`)
- **Optional:** `end_date`
- **Key columns:** date, stock_id, type, value, origin_name
- **描述:** 綜合損益表（季 / 年報，含 EPS）

### TaiwanStockBalanceSheet
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockBalanceSheet`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, type, value, origin_name
- **描述:** 資產負債表

### TaiwanStockCashFlowsStatement
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockCashFlowsStatement`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, type, value, origin_name
- **描述:** 現金流量表。`type` 含 `EffectOfExchangeRateChangesOnCashAndCashEquivalents`（匯率變動對現金及約當現金之影響，2013-03-31 起）

### TaiwanStockFinancialReportFile
- **Endpoint:** `/api/v4/storage_objects`（MCP tool `download_financial_report`）
- **Tier:** Sponsor Pro
- **Required:** `dataset=TaiwanStockFinancialReportFile`, `data_id` (股票代號), `year` (西元年), `quarter` (1～4), `report_category` (`financial_report` 財務報告／`annual_report` 股東會年報，年報只有 `quarter=4`)
- **Optional:** —
- **Key columns:** 回傳 PDF 檔（少數早期為 Word 檔），不是表格
- **描述:** 上市櫃公司財報與股東會年報原始檔（財報 2013Q1 起、年報 2013 年度起）。附註裡的營收細分（產品、地區、技術平台、製程）、存貨組成、轉投資處分、資本承諾等只在 PDF 裡；主要報表數字請用 TaiwanStockFinancialStatements／TaiwanStockBalanceSheet／TaiwanStockCashFlowsStatement。部分 PDF 的主要報表頁是影像、部分年報文字層損壞，工具會標出這些頁面

### TaiwanStockDividend
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockDividend`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, year, CashEarningsDistribution, StockEarningsDistribution, CashExDividendTradingDate, CashDividendPaymentDate
- **描述:** 股利政策（現金 / 股票股利、除息日）

### TaiwanStockDividendResult
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockDividendResult`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, before_price, after_price, stock_and_cache_dividend, reference_price
- **描述:** 除權除息結果（除權息前後股價、權息值）

### TaiwanStockMonthRevenue
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanStockMonthRevenue`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, revenue, revenue_month, revenue_year, create_time
- **描述:** 個股月營收。`create_time`（YYYY-MM-DD）是該筆資料**進入 FinMind 資料庫的日期**，自 2026-04-21 起才記錄（之前為空字串；2026-04-21 當天寫入者一律為該日初始值），不等於公開資訊觀測站正式公告時間，僅可作近似參考

### TaiwanStockCapitalReductionReferencePrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockCapitalReductionReferencePrice`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, ClosingPriceonTheLastTradingDay, PostReductionReferencePrice, LimitUp, LimitDown, OpeningReferencePrice, ExrightReferencePrice, ReasonforCapitalReduction
- **描述:** 減資恢復買賣參考價

### TaiwanStockMarketValue
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockMarketValue`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, market_value
- **描述:** 個股股價市值

### TaiwanStockDelisting
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockDelisting`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, stock_name, market (`twse` 終止上市 / `tpex` 終止上櫃), reason (下市原因；僅終止上櫃提供，`twse` 為空字串), transfer_date (上櫃轉上市日；沒有轉市場為空字串), date_source (`official` 官方清單日期 / `estimated` 以最後交易日推估)
- **描述:** 下市櫃公告；一個代號一列，同一代號多次終止時 `date` 為最後一次

### TaiwanStockMarketValueWeight
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockMarketValueWeight`, `start_date`
- **Optional:** `end_date`
- **Key columns:** rank, stock_id, stock_name, weight_per, date, type
- **描述:** 個股市值比重（加權指數成分）

### TaiwanStockSplitPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockSplitPrice`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, type, before_price, after_price
- **描述:** 股票分割後參考價

### TaiwanStockParValueChange
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockParValueChange`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, stock_name, before_close, after_ref_close
- **描述:** 變更面額恢復買賣參考價

## 台股 - 衍生性金融商品

### TaiwanFutOptDailyInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanFutOptDailyInfo`
- **Optional:** （無）
- **Key columns:** code, type, name
- **描述:** 期貨選擇權代號總覽

### TaiwanFuturesDaily
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanFuturesDaily`, `data_id` (期貨代號，如 `TX`), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, futures_id, contract_date, open, max, min, close, volume, settlement_price, open_interest, trading_session, best_bid, best_ask
- **描述:** 期貨日成交（含結算價、未平倉、最後最佳買賣價）
- **最後最佳買賣價:** `best_bid`／`best_ask` 為該交易時段（`trading_session`：`position` 一般 / `after_market` 盤後）的最後最佳買價／賣價，單一月份合約的 `0` 代表該時段收盤時沒有報價；價差合約（`contract_date` 含兩個月份）的報價可能是負數或 0，都屬正常值，因此價差合約的 `0` 可能是沒有報價，也可能是報價 0

### TaiwanFuturesKBar
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanFuturesKBar`, `data_id` (期貨代號，如 `TX`), `start_date` (single day)
- **Optional:** `period`（`1min` 預設 / `5min` / `10min` / `15min` / `30min` / `60min`，不收別名）
- **多週期 K 棒（period）:** 會員等級與計次同 1 分 K；`minute` 為 K 棒起始時間。日盤 08:45 起對齊（`60min` 為 08:45 ~ 12:45），13:45 併入前一根；夜盤 15:00 起對齊並跨午夜，05:00 併入前一根
- **Key columns:** date, futures_id, contract_date, minute, open, high, low, close, volume
- **描述:** 期貨分鐘 K 線（單日，1 分鐘粒度），資料區間 2011-01-03 ~ now。必須帶 `data_id`，不帶 `data_id` 查整日全商品不開放，請改用下方整日下載
- **Bulk download (Sponsor Pro):** `GET /api/v4/storage_objects?dataset=TaiwanFuturesKBar&date=YYYY-MM-DD` 一次取整日全部期貨商品的分 K parquet（signed URL，免逐檔查詢），最早 2011-01-03。此整日下載限 **Sponsor Pro**（與上方逐檔查詢的 Sponsor tier 不同）

### TaiwanOptionDaily
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanOptionDaily`, `data_id` (選擇權代號，如 `TXO`), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, option_id, contract_date, strike_price, call_put, open, max, min, close, volume, trading_session, best_bid, best_ask
- **描述:** 選擇權日成交（履約價、買賣權、最後最佳買賣價）
- **最後最佳買賣價:** `best_bid`／`best_ask` 為該交易時段（`trading_session`：`position` 一般 / `after_market` 盤後）的最後最佳買價／賣價，`0` 代表該時段收盤時沒有報價，不是價格為 0

### TaiwanFuturesTick
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanFuturesTick`, `data_id` (期貨代號), `start_date` (single day)
- **Optional:** （無）
- **Key columns:** contract_date, date, futures_id, price, volume
- **描述:** 期貨逐筆交易明細。必須帶 `data_id`，不帶 `data_id` 查整日全商品不開放，請改用下方整日下載
- **volume 計量:** 逐筆採「雙邊」計量（買賣方各記一次），加總約為 TaiwanFuturesDaily（單邊口數）的 **2 倍**，價差／組合單約 **4 倍**。**議價申報的鉅額交易不在逐筆資料中、但計入日成交量**，結算週前後逐筆量明顯少於日線 2 倍多為此原因，非逐筆缺漏
- **Bulk download (Sponsor Pro):** `GET /api/v4/storage_objects?dataset=TaiwanFuturesTick&date=YYYY-MM-DD` 一次取整日全市場 parquet（signed URL，免逐檔查詢）；SDK `taiwan_futures_tick(date='YYYY-MM-DD', use_object=True)`。**歷史整日檔案皆可下載**，最早 2011-01-03（與逐檔查詢的最早日相同）。此整日下載限 **Sponsor Pro**（與上方逐檔查詢的 Backer tier 不同）

### TaiwanOptionTick
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanOptionTick`, `data_id` (選擇權代號), `start_date` (single day)
- **Optional:** （無）
- **Key columns:** ExercisePrice, PutCall, contract_date, date, option_id, price, volume
- **描述:** 選擇權逐筆交易明細。必須帶 `data_id`，不帶 `data_id` 查整日全商品不開放，請改用下方整日下載。只有成交價與量，**沒有內外盤欄位**
- **volume 計量:** 逐筆採「雙邊」計量，同序列同時同價的 volume 加總必為偶數（常見兩筆相同紀錄，非重複）。逐序列核對：逐筆 volume 加總 ＝ 2 × `TaiwanOptionDaily` volume − 2 × 議價申報鉅額交易口數（議價申報鉅額不在逐筆中但計入日成交量）
- **夜盤交易日歸屬:** 交易日 D 的夜盤（after_market）＝前一營業日 15:00 ~ D 當日 05:00。逐筆 00:00–05:00 屬 D 的夜盤、08:45–13:45 屬 D 的一般時段（position）、15:00–24:00 屬**次一交易日**的夜盤
- **Bulk download (Sponsor Pro):** `GET /api/v4/storage_objects?dataset=TaiwanOptionTick&date=YYYY-MM-DD` 一次取整日全市場 parquet（signed URL，免逐檔查詢）；SDK `taiwan_option_tick(date='YYYY-MM-DD', use_object=True)`。**歷史整日檔案皆可下載**，最早 2011-01-03。此整日下載限 **Sponsor Pro**（與上方逐檔查詢的 Backer tier 不同）

### TaiwanFuturesInstitutionalInvestors
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanFuturesInstitutionalInvestors`, `data_id` (期貨代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** name, date, institutional_investors, long_deal_volume, long_deal_amount, short_deal_volume, short_deal_amount, long_open_interest_balance_volume, short_open_interest_balance_volume
- **描述:** 期貨三大法人多空口數與未平倉

### TaiwanOptionInstitutionalInvestors
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanOptionInstitutionalInvestors`, `data_id` (選擇權代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** name, date, call_put, institutional_investors, long_deal_volume, long_deal_amount, short_deal_volume, short_deal_amount, long_open_interest_balance_volume, short_open_interest_balance_volume
- **描述:** 選擇權三大法人

### TaiwanFuturesInstitutionalInvestorsAfterHours
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanFuturesInstitutionalInvestorsAfterHours`, `data_id` (期貨代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** futures_id, date, institutional_investors, long_deal_volume, long_deal_amount, short_deal_volume, short_deal_amount
- **描述:** 期貨夜盤三大法人

### TaiwanOptionInstitutionalInvestorsAfterHours
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanOptionInstitutionalInvestorsAfterHours`, `data_id` (選擇權代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** option_id, date, call_put, institutional_investors, long_deal_volume, long_deal_amount, short_deal_volume, short_deal_amount
- **描述:** 選擇權夜盤三大法人

### TaiwanFuturesDealerTradingVolumeDaily
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanFuturesDealerTradingVolumeDaily`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, dealer_code, dealer_name, futures_id, volume
- **描述:** 期貨各券商每日交易量

### TaiwanOptionDealerTradingVolumeDaily
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanOptionDealerTradingVolumeDaily`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, dealer_code, dealer_name, option_id, volume
- **描述:** 選擇權各券商每日交易量

### TaiwanFuturesOpenInterestLargeTraders
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanFuturesOpenInterestLargeTraders`, `data_id` (期貨代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** name, futures_id, buy_top5_trader_open_interest, sell_top5_trader_open_interest, buy_top10_trader_open_interest, sell_top10_trader_open_interest, date
- **描述:** 期貨大額交易人未沖銷部位（前 5 / 前 10）

### TaiwanOptionOpenInterestLargeTraders
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanOptionOpenInterestLargeTraders`, `data_id` (選擇權代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** name, option_id, put_call, buy_top5_trader_open_interest, sell_top5_trader_open_interest, buy_top10_trader_open_interest, sell_top10_trader_open_interest, date
- **描述:** 選擇權大額交易人未沖銷部位

### TaiwanFuturesSpreadTrading
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanFuturesSpreadTrading`, `data_id` (期貨代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, futures_id, contract_date, open, max, min, close
- **描述:** 期貨價差行情（跨月價差）

### TaiwanFuturesBasis
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanFuturesBasis`, `start_date`
- **Optional:** `data_id` (期貨代號，如 `TX`、`CDF`；省略則只回傳 `start_date` 單日的全部期貨), `end_date`
- **Key columns:** date, futures_id, contract_date, underlying_id (標的代號，如 `TAIEX`、`2330`), underlying_price (標的收盤價), settlement_price (期貨結算價，到期日為最後結算價), basis (基差), basis_per (基差率，單位 %)
- **描述:** 期貨標的價與基差。`basis` = 標的收盤價 − 期貨結算價，`basis_per` = 基差 ÷ 標的收盤價 × 100；市場口語的「正價差」（期貨高於現貨）時 `basis` 為**負**。現貨 13:30、期貨 13:45 收盤，基差包含這段時間的價格變動，需要同一時點比較可用分 K 自行計算。涵蓋 TX、MTX、TMF、TE、ZEF、TF、ZFF、GTF、XIF、股票期貨（含 ETF）；不含調整契約（如 `CD1`）、價差組合、夜盤，以及國外指數／匯率／商品期貨。資料區間 1999-01-05 ~ now：TX 1999-01-05 起；TE、TF 2005-01-03 起；GTF、XIF 2007-10-08 起；股票期貨 2010-01-25 起；其餘依商品上市日。標的或期貨沒有價格的日子沒有該列

### TaiwanFuturesBlockTradingDailyReport
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanFuturesBlockTradingDailyReport`, `start_date` (single day)
- **Optional:** `data_id` (期貨代碼，如 `TX`；省略則回傳當日全部商品)
- **Key columns:** date, futures_id, contract_date, price, dealer_code, dealer_name, buy (買進口數), sell (賣出口數), trading_session (`position` 一般時段 / `after_market` 盤後時段)
- **描述:** 期貨鉅額交易買賣日報表；每列是一家期貨商在一個契約、一個價位的買進與賣出口數合計，不是逐筆成交，同價位有多家買方或賣方時無法得知誰和誰成交。`dealer_code` 以 `999` 結尾、名稱帶「自營」為期貨商自營，其餘不能視為期貨商自己的部位。單次請求只提供一天資料，沒有鉅額交易的日子回傳空資料。資料區間 2026-12-24 ~ now

### TaiwanOptionBlockTradingDailyReport
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanOptionBlockTradingDailyReport`, `start_date` (single day)
- **Optional:** `data_id` (選擇權代碼，如 `TXO`；週選擇權要帶週選代碼如 `TX5`，帶 `TXO` 只回月選擇權；省略則回傳當日全部商品)
- **Key columns:** date, option_id, contract_date, strike_price, call_put (`call` / `put`), price, dealer_code, dealer_name, buy (買進口數), sell (賣出口數), trading_session (`position` 一般時段 / `after_market` 盤後時段)
- **描述:** 選擇權鉅額交易買賣日報表；每列是一家期貨商在一個契約、一個價位的買進與賣出口數合計，不是逐筆成交，同價位有多家買方或賣方時無法得知誰和誰成交。`dealer_code` 以 `999` 結尾、名稱帶「自營」為期貨商自營，其餘不能視為期貨商自己的部位。單次請求只提供一天資料，沒有鉅額交易的日子回傳空資料。週選擇權沿用期交所原始報表寫法：`option_id` 為週選代碼、`contract_date` 只有年月，如 `TX5`／`202612` 即 `TXO`／`202612W5`；`TX1`～`TX5`（週三到期）對應 `TXO`+`W1`～`W5`，`TXU`/`TXV`/`TXX`/`TXY`/`TXZ`（週五到期）對應 `TXO`+`F1`～`F5`。資料區間 2026-12-24 ~ now

### TaiwanFuturesFinalSettlementPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanFuturesFinalSettlementPrice`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, contract_month, futures_id, settlement_price
- **描述:** 期貨最後結算價

### TaiwanOptionFinalSettlementPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanOptionFinalSettlementPrice`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, contract_month, option_id, settlement_price
- **描述:** 選擇權最後結算價

### TaiwanFuturesSpreadTick
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanFuturesSpreadTick`, `data_id` (期貨代號，如 `CAF`), `start_date` (single day)
- **Optional:** （無）
- **Key columns:** date, time, futures_id, contract_date, price, volume, near_price, far_price, spread_to_spread
- **描述:** 期貨價差（近月/遠月）每筆成交；單次請求只提供一天資料，自 2026-04-27 起逐交易日累積（暫不含更早歷史回補）

### TaiwanOptionVix
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanOptionVix`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, time, vix
- **描述:** 臺指選擇權波動率指數（VIX）；含日期、時間、波動率指數，資料區間 2026-03-01 ~ now

## 台股 - 即時資料

> 此分類所有 dataset 都需要 **Sponsor** 方案。

### taiwan_stock_tick_snapshot
- **Endpoint:** `/api/v4/taiwan_stock_tick_snapshot`（dedicated；**不在** `/api/v4/data` 的 `dataset` enum 內，帶 `dataset=` 走通用路徑會被拒）
- **Tier:** Sponsor
- **Required:** `data_id` (股票代號；亦支援 3 碼指數代號如 `001` 加權指數、6 碼權證代號如 `030001`、`05170T`)
- **Optional:** `data_id` 可帶多個一次取得（個股、指數、權證可混在同一個 list，回傳順序同請求），或留空 `data_id=""` 一次取全部（2027-01-31 前；**不含權證**）
- **權證:** `data_id` 帶權證代號（固定 6 碼英數，如 `030001`、`05170T`）即可查權證即時報價，欄位與個股相同；不帶 `data_id` 查全部時不含權證，權證一定要指定代號。更新頻率：Sponsor 每 10 秒；Sponsor Pro 依權證活躍度分級——最近 300 秒內有成交每 1 秒、近 5 個交易日有成交每 5 秒、其餘每 10 秒
- **注意:** 依臺灣證券交易所規範，自 2027-02-01 起，台股即時報價 snapshot 每次請求最多 50 檔，且不再支援不帶 data_id 一次取得全部股票，請改為分批帶入 data_id（每次最多 50 檔）。
- **Key columns:** close, high, low, open, volume, total_volume, change_price, change_rate, date, stock_id
- **Sponsor Pro 額外欄位（盤中零股）:** Sponsor Pro 方案的回應另含上市櫃股票的盤中零股報價（盤中零股 09:00~13:30；13:40 後含盤後零股（成交價、時間、最佳一檔委買委賣價為盤後零股，累計成交量為盤中＋盤後合計）；`odd_lot_open` / `odd_lot_high` / `odd_lot_low` 仍為盤中零股的值，收盤後最佳一檔委買委賣量為 0）：`odd_lot_date`（零股最近成交時間）、`odd_lot_open` / `odd_lot_high` / `odd_lot_low` / `odd_lot_close`（零股開高低收）、`odd_lot_change_price`（零股漲跌）、`odd_lot_change_rate`（零股漲跌幅，單位 %）、`odd_lot_total_volume`（零股累計成交量，單位：股）、`odd_lot_buy_price` / `odd_lot_buy_volume`（零股最佳一檔委買價／委買量，量單位：股）、`odd_lot_sell_price` / `odd_lot_sell_volume`（零股最佳一檔委賣價／委賣量，量單位：股）、`odd_lot_is_simulated`（是否為零股試撮，布林值）。興櫃股票這些欄位為 null；指數（如 `001`）沒有零股欄位；Sponsor 方案的回應不含 `odd_lot_*` 欄位
- **描述:** 台股即時報價（快照）

### TaiwanFutOptTickInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Sponsor
- **Required:** `dataset=TaiwanFutOptTickInfo`
- **Optional:** （無）
- **Key columns:** code, callput, date, name
- **描述:** 期貨選擇權即時總覽

### taiwan_futures_snapshot
- **Endpoint:** `/api/v4/taiwan_futures_snapshot`（dedicated；**不在** `/api/v4/data` 的 `dataset` enum 內）
- **Tier:** Sponsor
- **Required:** `data_id` (期貨代號，如 `TX`)
- **Optional:** 留空 `data_id=""` 一次取全部
- **Key columns:** open, high, low, close, volume, total_volume, change_price, change_rate, date, futures_id
- **描述:** 期貨即時報價（快照）

### taiwan_options_snapshot
- **Endpoint:** `/api/v4/taiwan_options_snapshot`（dedicated；**不在** `/api/v4/data` 的 `dataset` enum 內）
- **Tier:** Sponsor
- **Required:** `data_id` (選擇權契約系列代碼)
- **Optional:** 留空 `data_id=""` 一次取全部
- **Key columns:** open, high, low, close, volume, total_volume, change_price, change_rate, date, options_id
- **描述:** 臺指選擇權即時報價（快照，約 30 秒更新一次）
- **契約系列 `data_id`:** `TXO` 月選；`TX1` ~ `TX5` 週選（當月第 1 ~ 5 個**星期三**到期）；`TXU` `TXV` `TXX` `TXY` `TXZ` 週選（當月第 1 ~ 5 個**星期五**到期）。部分代碼在特定月份查無資料屬正常（契約尚未掛牌，或該月不存在該週次，例如某月只有 4 個星期五）
- **注意:** 若某契約當日尚無成交，回傳的是該契約**最後一次有成交**的價量；要判斷是否為當日即時報價請以回傳的 `date` 欄位為準

## 台股 - 可轉債

> 此分類所有 dataset 都需要 **Backer** 或 **Sponsor** 方案。

### TaiwanStockConvertibleBondInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockConvertibleBondInfo`
- **Optional:** （無）
- **Key columns:** cb_id, cb_name, InitialDateOfConversion, DueDateOfConversion
- **描述:** 可轉債總覽（含可轉債起 / 迄日）

### TaiwanStockConvertibleBondDaily
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockConvertibleBondDaily`, `data_id` (可轉債代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** cb_id, cb_name, close, open, max, min, volume, date
- **描述:** 可轉債日成交

### TaiwanStockConvertibleBondInstitutionalInvestors
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockConvertibleBondInstitutionalInvestors`, `data_id` (可轉債代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** cb_id, date, Foreign_Investment_Buy, Foreign_Investment_Sell, Investment_Trust_Buy, Investment_Trust_Sell, Dealer_Buy, Dealer_Sell
- **描述:** 可轉債三大法人

### TaiwanStockConvertibleBondDailyOverview
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockConvertibleBondDailyOverview`, `data_id` (可轉債代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** cb_id, ConversionPrice, IssuanceAmount, OutstandingAmount, date
- **描述:** 可轉債每日總覽（轉換價、發行 / 流通在外金額）

### TaiwanStockConvertibleBondMonthlyAnalysis
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockConvertibleBondMonthlyAnalysis`, `start_date`
- **Optional:** `data_id` (可轉債代號), `end_date`
- **Key columns:** date, cb_id, cb_name, cb_name_en, custody_balance, last_month_balance, change, change_percent, issued_units, custody_accounts, pledged_units
- **描述:** 可轉換公司債月份分析表（每月保管餘額、上月餘額、增減、發行單位數、保管戶數、設質單位數）；資料區間 2026-05-01 ~ now

### TaiwanStockConvertibleBondPutProvision
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockConvertibleBondPutProvision`, `start_date`
- **Optional:** `data_id` (可轉債代號；省略則回傳區間內所有可轉債), `end_date`
- **Key columns:** date (賣回基準日), cb_id, cb_name, PutPrice, PutYieldRate
- **描述:** 可轉債賣回權時程（賣回基準日、賣回金額、賣回收益率）；資料區間 2011-06-22 ~ now，含未來已公告場次（通常提前約一年公告），end_date 可設未來日期。與 TaiwanStockConvertibleBondDailyOverview 的賣回欄位（僅賣回程序公告期間有值）互補

### TaiwanAssetSwapFixedIncomeDaily
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanAssetSwapFixedIncomeDaily`, `start_date`
- **Optional:** `data_id` (可轉債代號，如 `17172`；省略則查當日全部標的), `end_date`
- **Key columns:** date, stock_id, stock_name, notional_amount, number_of_transactions, rate_lowest, rate_highest, rate_average, contract_term_years
- **描述:** 可轉債資產交換（AS）固定收益日成交資訊；每日名目本金、成交筆數與最低 / 最高 / 平均利率、合約期間（年），資料區間 2011-05-03 ~ now

### TaiwanAssetSwapOptionDaily
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanAssetSwapOptionDaily`, `start_date`
- **Optional:** `data_id` (可轉債代號，如 `17172`；省略則查當日全部標的), `end_date`
- **Key columns:** date, stock_id, stock_name, notional_amount, number_of_transactions, premium_lowest, premium_highest, premium_average, contract_term_years
- **描述:** 可轉債資產交換選擇權（ASO）日成交資訊；每日名目本金、成交筆數與最低 / 最高 / 平均權利金、合約期間（年），資料區間 2011-05-03 ~ now

## 台股 - 其他

### TaiwanStockNews
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanStockNews`, `data_id` (股票代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, description, link, source, title
- **描述:** 個股相關新聞（標題、連結、摘要）

### TaiwanBusinessIndicator
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanBusinessIndicator`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, leading, coincident, lagging, monitoring, monitoring_color
- **描述:** 景氣對策信號（領先 / 同時 / 落後指標 + 燈號）

### TaiwanStockIndustryChain
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=TaiwanStockIndustryChain`, `data_id` (股票代號)
- **Optional:** `start_date`
- **Key columns:** stock_id, industry, sub_industry, date
- **描述:** 產業鏈分類（上中下游）

### TaiwanGoldSpotPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free(w/ data_id)
- **Required:** `dataset=TaiwanGoldSpotPrice`, `data_id` (`AU9901` 臺銀金 / `AU9902` 一銀金), `start_date`
- **Optional:** `end_date`；省略 `data_id` 時只回傳 `start_date` 當天全部商品（需 Backer 以上）
- **Key columns:** date, stock_id, max, min, average_price (元／台錢), Trading_Volume (台錢), Trading_turnover (成交筆數)
- **描述:** 台灣黃金現貨日成交資訊；沒有開盤價與收盤價，無成交的日子價量為 0。與國際金價 `GoldPrice` 不同。資料區間 2015-01-05 ~ now

## 國際市場

### USStockInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=USStockInfo`
- **Optional:** （無）
- **Key columns:** date, stock_id, Country, MarketCap, stock_name
- **描述:** 美股代號總覽

### USStockPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=USStockPrice`, `data_id` (美股代號，如 `AAPL`), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, Open, High, Low, Close, Adj_Close, Volume
- **描述:** 美股日成交（含調整收盤價）

### USStockPriceMinute
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=USStockPriceMinute`, `data_id` (美股代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, open, high, low, close, volume
- **描述:** 美股分鐘 K

### UKStockInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=UKStockInfo`
- **Optional:** （無）
- **Key columns:** date, stock_id, Country, stock_name
- **描述:** 英股代號總覽

### UKStockPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=UKStockPrice`, `data_id` (英股代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, Open, High, Low, Close, Adj_Close, Volume
- **描述:** 英股日成交

### EuropeStockInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=EuropeStockInfo`
- **Optional:** （無）
- **Key columns:** date, stock_id, Market, stock_name
- **描述:** 歐股代號總覽

### EuropeStockPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=EuropeStockPrice`, `data_id` (歐股代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, Open, High, Low, Close, Adj_Close, Volume
- **描述:** 歐股日成交

### JapanStockInfo
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=JapanStockInfo`
- **Optional:** （無）
- **Key columns:** date, stock_id, Exchange, Sector, stock_name
- **描述:** 日股代號總覽

### JapanStockPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=JapanStockPrice`, `data_id` (日股代號), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, stock_id, Open, High, Low, Close, Adj_Close, Volume
- **描述:** 日股日成交

## 全球總經

### TaiwanExchangeRate
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=TaiwanExchangeRate`, `start_date`
- **Optional:** `data_id` (幣別，如 `USD`、`JPY`、`EUR`、`GBP`、`CNY`、`HKD`、`AUD`、`CAD`、`CHF`、`IDR`、`KRW`、`MYR`、`NZD`、`PHP`、`SEK`、`SGD`、`THB`、`VND`、`ZAR`), `end_date`
- **Key columns:** date, currency, cash_buy, cash_sell, spot_buy, spot_sell
- **描述:** 台灣銀行牌告匯率（現金 / 即期買賣）

### InterestRate
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=InterestRate`, `data_id` (央行代號，如 `FED`、`ECB`、`BOJ`、`BOE`、`RBA`、`PBOC`、`BOC`、`RBNZ`、`RBI`、`CBR`、`BCB`、`SNB`), `start_date`
- **Optional:** `end_date`
- **Key columns:** country, date, interest_rate
- **描述:** 各國央行政策利率

### GoldPrice
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=GoldPrice`, `start_date`
- **Optional:** `end_date`
- **Key columns:** Price, date
- **描述:** 國際黃金現貨價格

### CrudeOilPrices
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=CrudeOilPrices`, `data_id` (`WTI` 或 `Brent`), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, name, price
- **描述:** 原油價格（WTI / Brent）

### GovernmentBondsYield
- **Endpoint:** `/api/v4/data`
- **Tier:** Free
- **Required:** `dataset=GovernmentBondsYield`, `data_id` (美債年期，如 `"United States 10-Year"`，可選 1-Month ~ 30-Year), `start_date`
- **Optional:** `end_date`
- **Key columns:** date, name, value
- **描述:** 美國國債殖利率

### CnnFearGreedIndex
- **Endpoint:** `/api/v4/data`
- **Tier:** Backer
- **Required:** `dataset=CnnFearGreedIndex`, `start_date`
- **Optional:** `end_date`
- **Key columns:** date, fear_greed, fear_greed_emotion
- **描述:** CNN 恐懼貪婪指數
