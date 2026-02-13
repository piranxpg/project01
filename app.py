from __future__ import annotations

from datetime import date, timedelta
from typing import Dict, Tuple

import pandas as pd
from flask import Flask, jsonify, render_template
from pykrx import stock

app = Flask(__name__)

PERIODS = {
    "daily": 1,
    "weekly": 7,
    "monthly": 30,
    "yearly": 365,
}


def _fmt_day(d: date) -> str:
    return d.strftime("%Y%m%d")


def _load_close_by_ticker(target: date, max_lookback_days: int = 14) -> Tuple[str, pd.DataFrame]:
    """target 이전에서 가장 가까운 거래일 ETF 종가 테이블을 반환한다."""
    for offset in range(max_lookback_days + 1):
        probe = target - timedelta(days=offset)
        day = _fmt_day(probe)
        frame = stock.get_etf_ohlcv_by_ticker(day)
        if frame is not None and not frame.empty:
            close_df = frame[["종가"]].rename(columns={"종가": "close"})
            close_df.index.name = "ticker"
            return day, close_df
    raise RuntimeError(f"{target} 기준 ETF 거래 데이터를 찾지 못했습니다.")


def _calc_returns() -> Dict[str, Dict[str, float | str]]:
    today = date.today()
    end_day, end_close = _load_close_by_ticker(today)

    base = end_close.rename(columns={"close": "end_close"})

    results = base.copy()
    for label, days in PERIODS.items():
        start_target = today - timedelta(days=days)
        start_day, start_close = _load_close_by_ticker(start_target)
        merged = results.join(start_close.rename(columns={"close": f"start_{label}"}), how="inner")
        merged[f"return_{label}"] = (merged["end_close"] / merged[f"start_{label}"] - 1.0) * 100
        results = merged
        results[f"date_{label}"] = start_day

    names = stock.get_etf_ticker_name
    results["name"] = [names(ticker) for ticker in results.index]
    results["date_end"] = end_day

    cols = [
        "name",
        "date_end",
        "date_daily",
        "date_weekly",
        "date_monthly",
        "date_yearly",
        "return_daily",
        "return_weekly",
        "return_monthly",
        "return_yearly",
    ]
    ordered = results[cols].sort_values("return_yearly", ascending=False)

    output: Dict[str, Dict[str, float | str]] = {}
    for ticker, row in ordered.iterrows():
        output[ticker] = {
            "name": row["name"],
            "dates": {
                "end": row["date_end"],
                "daily": row["date_daily"],
                "weekly": row["date_weekly"],
                "monthly": row["date_monthly"],
                "yearly": row["date_yearly"],
            },
            "returns": {
                "daily": round(float(row["return_daily"]), 2),
                "weekly": round(float(row["return_weekly"]), 2),
                "monthly": round(float(row["return_monthly"]), 2),
                "yearly": round(float(row["return_yearly"]), 2),
            },
        }

    return output


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/returns")
def returns_api():
    try:
        data = _calc_returns()
        return jsonify({"ok": True, "data": data})
    except Exception as exc:  # noqa: BLE001
        return jsonify({"ok": False, "error": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
