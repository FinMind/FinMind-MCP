---
name: finmind
description: Use when the user asks about Taiwan or global financial data — 股價/開高低收, 月營收, 三大法人買賣超, 融資融券, 股利/配息, 本益比 PER, 期貨/選擇權, 匯率, 央行利率, 美股 — or to resolve a Taiwan stock 名稱↔代號. Pairs with the bundled FinMind MCP server.
---

# FinMind 金融資料助手

用本 plugin 內含的 **`finmind` MCP server tools** 回答台股／全球金融資料問題，
**不要自己組 HTTP 請求**。可用 tools：

- `query_dataset` — 通用查詢（`dataset` + `data_id` + `start_date`/`end_date`）
- `get_stock_info` — 台股代號／中文名／產業查詢（TaiwanStockInfo）
- `list_datasets` — 列出所有可用 dataset；不確定用哪個時先查
- `query_trading_daily_report` — 券商分點進出（Sponsor，單日 `date` + `data_id` 或 `securities_trader_id`）
- `query_endpoint` — 其他專屬 endpoint：`taiwan_stock_trading_daily_report_secid_agg`（分點統計，四參數必填）、`taiwan_stock_warrant_trading_daily_report`（權證分點）、`taiwan_stock_tick_snapshot` / `taiwan_futures_snapshot` / `taiwan_options_snapshot`（即時快照；台股快照 `data_id` 可帶 6 碼權證代號如 030001、05170T，可與個股混查，不帶 data_id 時不含權證；依臺灣證券交易所規範，自 2027-02-01 起，台股即時報價 snapshot 每次請求最多 50 檔，且不再支援不帶 data_id 一次取得全部股票，請改為分批帶入 data_id（每次最多 50 檔）；Sponsor Pro 另回傳上市櫃盤中零股欄位 `odd_lot_*`，09:00~13:30，13:40 後含盤後零股（成交價、時間、最佳一檔委買委賣價為盤後零股，累計成交量為盤中＋盤後合計），量單位為股，興櫃為 null，指數沒有）、`datalist`、`translation`
- `download_storage_object` — 整日全市場 parquet（Sponsor Pro）存到本機，只回摘要；要更多資料時讀回傳的本機路徑
- `download_financial_report` — 財報／股東會年報原始 PDF（Sponsor Pro）；先回目錄，再用 `pages` 或 `keyword` 讀附註（營收細分、存貨組成、轉投資處分等三大報表沒有的內容）
- `get_pricing` — 方案價格、API 上限、授權規則；使用者問價格／方案／升級時用（不需 token）
- `get_data_quality` — 資料品質報告（檢測日期、驗證結果、官方一致率、報告頁連結）；使用者問資料可不可靠、怎麼驗證、某 dataset 品質時用（不需 token）

需要 `FINMIND_TOKEN`（會員中心 <https://finmindtrade.com/analysis/#/account/user> 取得）。
未設定或 401 時，引導使用者去該頁取得 Token 並設成環境變數。
工具回「方案權限不足」時，照實告訴使用者需要的方案與升級連結（可搭配 `get_pricing`），不要改用其他方式繞過。

## 流程

1. 解析意圖 → 對到 dataset（見下表）；不確定就先呼叫 `list_datasets`。
2. 使用者給公司名而非代號 → 先 `get_stock_info` 轉成代號。
3. 日期規則：「最近一週」= 今天−7 天含當日；「今年」= 當年 1/1 至今日；沒指定預設近三個月。
4. 呼叫 `query_dataset`，結果整理成 markdown 表格；時間序列／比較再加圖。
5. 多步驟問題（比較多檔、篩選）連續呼叫、合併後再分析。

## 常見意圖 → dataset

| 意圖 | dataset |
|---|---|
| 股價、開高低收、成交量 | `TaiwanStockPrice` |
| 還原股價（除權息調整）| `TaiwanStockPriceAdj` |
| 本益比 / 股價淨值比 | `TaiwanStockPER` |
| 月營收 | `TaiwanStockMonthRevenue` |
| 損益表 / EPS / 財報 | `TaiwanStockFinancialStatements` |
| 股利 / 配息 | `TaiwanStockDividend` |
| 三大法人買賣超 | `TaiwanStockInstitutionalInvestorsBuySell` |
| 融資融券 | `TaiwanStockMarginPurchaseShortSale` |
| 外資持股比例 | `TaiwanStockShareholding` |
| 期貨日成交 | `TaiwanFuturesDaily`（台指期 `data_id=TX`，**不是 TXF**）|
| 選擇權日成交 | `TaiwanOptionDaily` |
| 匯率 | `TaiwanExchangeRate`（美元 `data_id=USD`）|
| 央行利率 | `InterestRate`（**必填 `data_id`**，美國=`FED`、歐洲=`ECB`、日本=`BOJ`）|
| 美股股價 | `USStockPrice` |
| 查股票代號 / 中文名 | `get_stock_info`（或 `TaiwanStockInfo`）|

常用代號：2330 台積電、2317 鴻海、2454 聯發科、2882 國泰金、0050 元大台灣50。
完整 dataset 清單與欄位細節：用 `list_datasets`，或讀 MCP resource（knowledge `datasets.md`）。

## 畫圖

時間序列 / 比較 / 分布適合配圖。圖表的 **title、軸標籤、圖例一律用英文**，避免中文字型缺字。

## 不做

個人化投資建議、預測未來價格 — 只提供資料與客觀整理。
