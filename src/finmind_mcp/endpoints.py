"""Registry of the FinMind v4 dedicated endpoints exposed via `query_endpoint`.

`/api/v4/data` covers most datasets, but a few are served only by their own
path with their own parameter set. Every entry here is publicly documented in
FinMind-Doc (`docs/llms.txt` / tutor) and was verified against the live API.
Adding an endpoint = adding one entry; the `query_endpoint` tool schema,
description, parameter validation and the tier hint all derive from this dict.

Deliberately NOT exposed:
- `/login`（需帳號密碼；MCP 一律用 token）
- `/health`（維運用）、`/websocket`（串流，不適合一問一答的 tool）
- `storage_objects` 走獨立工具 `download_storage_object`（回檔案，不回 JSON）
- `storage_objects?dataset=TaiwanStockFinancialReportFile` 走獨立工具 `download_financial_report`（回 PDF）
"""

from __future__ import annotations

from typing import Any

# Parameters a caller may pass to `query_endpoint` (union over all endpoints).
PARAM_NAMES = (
    "data_id",
    "securities_trader_id",
    "date",
    "start_date",
    "end_date",
    "dataset",
)

DATALIST_DATASETS = (
    "CrudeOilPrices",
    "CurrencyCirculation",
    "GovernmentBonds",
    "GovernmentBondsYield",
    "InterestRate",
    "TaiwanExchangeRate",
)

TRANSLATION_DATASETS = (
    "RawMaterialFuturesPrices",
    "TaiwanFutures",
    "TaiwanOption",
    "TaiwanStockBalanceSheet",
    "TaiwanStockCashFlowsStatement",
    "TaiwanStockDividend",
    "TaiwanStockFinancialStatements",
    "TaiwanStockInstitutionalInvestorsBuySell",
    "TaiwanStockMarginPurchaseShortSale",
    "TaiwanStockShareholding",
    "TaiwanStockTotalMarginPurchaseShortSale",
    "USStockPrice",
)

# required:   every param must be present
# one_of:     at least one of these must be present
# optional:   allowed but not required
# multi:      params that accept a list (sent as repeated query keys)
ENDPOINTS: dict[str, dict[str, Any]] = {
    "taiwan_stock_trading_daily_report": {
        "dataset": "TaiwanStockTradingDailyReport",
        "tier": "Sponsor",
        "required": ("date",),
        "one_of": ("data_id", "securities_trader_id"),
        "optional": (),
        "multi": (),
        "summary": (
            "分點進出（單日）：data_id=股票代號 或 securities_trader_id=券商分點代號"
            "（擇一或都帶），date=單日"
        ),
    },
    "taiwan_stock_warrant_trading_daily_report": {
        "dataset": "TaiwanStockWarrantTradingDailyReport",
        "tier": "Sponsor",
        "required": ("date",),
        "one_of": ("data_id", "securities_trader_id"),
        "optional": (),
        "multi": (),
        "summary": (
            "權證分點進出（單日，2023-06-21 起）：data_id=權證代號 或 "
            "securities_trader_id=券商分點代號，date=單日"
        ),
    },
    "taiwan_stock_trading_daily_report_secid_agg": {
        "dataset": "TaiwanStockTradingDailyReportSecIdAgg",
        "tier": "Sponsor",
        "required": ("data_id", "securities_trader_id", "start_date", "end_date"),
        "one_of": (),
        "optional": (),
        "multi": (),
        "summary": (
            "券商分點統計（每日每股每分點買賣股數與均價，2021-06-30 起）："
            "data_id、securities_trader_id、start_date、end_date 皆必填"
        ),
    },
    "taiwan_stock_tick_snapshot": {
        "dataset": "taiwan_stock_tick_snapshot",
        "tier": "Sponsor",
        "required": (),
        "one_of": (),
        "optional": ("data_id",),
        "multi": ("data_id",),
        "summary": (
            "台股即時報價快照：data_id=股票代號、3 碼指數代號（如 001 加權指數）"
            "或 6 碼權證代號（如 030001、05170T），"
            "可傳陣列一次取多檔（個股與權證可混查，回傳順序同請求）；"
            "目前省略則回全市場（不含權證，權證須帶 data_id）。"
            "權證欄位與個股相同；更新頻率 Sponsor 每 10 秒，"
            "Sponsor Pro 依權證活躍度分級：最近 300 秒內有成交每 1 秒、"
            "近 5 個交易日有成交每 5 秒、其餘每 10 秒。"
            "依臺灣證券交易所規範，自 2027-02-01 起，"
            "台股即時報價 snapshot 每次請求最多 50 檔，"
            "且不再支援不帶 data_id 一次取得全部股票，"
            "請改為分批帶入 data_id（每次最多 50 檔）。"
            "Sponsor Pro 另回傳上市櫃盤中零股欄位 odd_lot_*"
            "（盤中零股 09:00~13:30；13:40 後含盤後零股：成交價、時間、"
            "最佳一檔委買委賣價為盤後零股，累計成交量為盤中＋盤後合計，"
            "開高低仍為盤中零股；odd_lot_date 零股最近成交時間、"
            "odd_lot_open/high/low/close、odd_lot_change_price、"
            "odd_lot_change_rate（%）、odd_lot_total_volume（股）、"
            "odd_lot_buy_price/odd_lot_buy_volume 最佳一檔委買價／量（股）、"
            "odd_lot_sell_price/odd_lot_sell_volume 最佳一檔委賣價／量（股）、"
            "odd_lot_is_simulated 是否為零股試撮；興櫃為 null，指數沒有）"
        ),
    },
    "taiwan_futures_snapshot": {
        "dataset": "taiwan_futures_snapshot",
        "tier": "Sponsor",
        "required": (),
        "one_of": (),
        "optional": ("data_id",),
        "multi": ("data_id",),
        "summary": "期貨即時報價快照：data_id=期貨代號（如 TXF），省略則回全部",
    },
    "taiwan_options_snapshot": {
        "dataset": "taiwan_options_snapshot",
        "tier": "Sponsor",
        "required": (),
        "one_of": (),
        "optional": ("data_id",),
        "multi": ("data_id",),
        "summary": (
            "選擇權即時報價快照：data_id=契約系列（TXO 月選、TX1~TX5 週三週選、"
            "TXU/TXV/TXX/TXY/TXZ 週五週選），省略則回全部（約 2000 列）"
        ),
    },
    "datalist": {
        "dataset": None,
        "tier": "Free",
        "required": ("dataset",),
        "one_of": (),
        "optional": (),
        "multi": (),
        "summary": (
            "列出某 dataset 可用的 data_id 值；dataset 只接受 "
            + "、".join(DATALIST_DATASETS)
        ),
    },
    "translation": {
        "dataset": None,
        "tier": "Free",
        "required": ("dataset",),
        "one_of": (),
        "optional": (),
        "multi": (),
        "summary": (
            "欄位中英對照（財報 type 等）；dataset 只接受 "
            + "、".join(TRANSLATION_DATASETS)
        ),
    },
}

# Datasets that `/api/v4/data` rejects (422) — they only live on a dedicated
# endpoint. `query_dataset` answers these with a pointer instead of a doomed call.
DEDICATED_ONLY_DATASETS: dict[str, str] = {
    "TaiwanStockTradingDailyReportSecIdAgg": "taiwan_stock_trading_daily_report_secid_agg",
    "taiwan_stock_tick_snapshot": "taiwan_stock_tick_snapshot",
    "taiwan_futures_snapshot": "taiwan_futures_snapshot",
    "taiwan_options_snapshot": "taiwan_options_snapshot",
}


# --- storage_objects ---------------------------------------------------------

# Whole-day parquet datasets (Sponsor Pro). Value = column that `data_id`
# filters on. Column names verified against real files (2026-10-16).
STORAGE_OBJECT_DATASETS: dict[str, str] = {
    "TaiwanStockPriceTick": "stock_id",
    "TaiwanStockKBar": "stock_id",
    "TaiwanStockTradingDailyReport": "stock_id",
    "TaiwanStockWarrantTradingDailyReport": "stock_id",
    "TaiwanStockTradingDailyReportSecIdAgg": "stock_id",
    "TaiwanFuturesTick": "futures_id",
    "TaiwanFuturesKBar": "futures_id",
    "TaiwanOptionTick": "option_id",
}

STORAGE_OBJECT_TIER = "Sponsor Pro"

# 財報／年報 PDF（storage_objects 依 data_id + year + quarter + report_category 定位）
FINANCIAL_REPORT_DATASET = "TaiwanStockFinancialReportFile"
FINANCIAL_REPORT_CATEGORIES = {
    "financial_report": "財務報告（季報／半年報／年度財報）",
    "annual_report": "股東會年報（只有 quarter=4）",
}

# Datasets whose whole-day file carries a `securities_trader_id` column.
STORAGE_OBJECT_BROKER_DATASETS = frozenset(
    {
        "TaiwanStockTradingDailyReport",
        "TaiwanStockWarrantTradingDailyReport",
        "TaiwanStockTradingDailyReportSecIdAgg",
    }
)


def validate_params(endpoint: str, params: dict[str, Any]) -> str | None:
    """Return a 繁中 error message if `params` don't fit `endpoint`, else None."""
    spec = ENDPOINTS[endpoint]
    allowed = set(spec["required"]) | set(spec["one_of"]) | set(spec["optional"])
    extra = sorted(k for k in params if k not in allowed)
    if extra:
        return (
            f"`{endpoint}` 不接受參數 {', '.join(f'`{k}`' for k in extra)}。"
            f"可用參數：{_fmt_allowed(spec)}。"
        )
    missing = [k for k in spec["required"] if not params.get(k)]
    if missing:
        return (
            f"`{endpoint}` 缺少必填參數 {', '.join(f'`{k}`' for k in missing)}。"
            f"可用參數：{_fmt_allowed(spec)}。"
        )
    if spec["one_of"] and not any(params.get(k) for k in spec["one_of"]):
        return (
            f"`{endpoint}` 需要 {' 或 '.join(f'`{k}`' for k in spec['one_of'])}"
            "（至少帶一個）。"
        )
    for key, value in params.items():
        if isinstance(value, list) and key not in spec["multi"]:
            return f"`{endpoint}` 的 `{key}` 只接受單一值，不接受陣列。"
    return None


def _fmt_allowed(spec: dict[str, Any]) -> str:
    parts = []
    if spec["required"]:
        parts.append("必填 " + "、".join(spec["required"]))
    if spec["one_of"]:
        parts.append("擇一 " + "/".join(spec["one_of"]))
    if spec["optional"]:
        parts.append("選填 " + "、".join(spec["optional"]))
    return "；".join(parts) or "（無）"
