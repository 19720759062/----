from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw_30"
CLEAN_DIR = ROOT / "data" / "clean_30"
REPORT_DIR = ROOT / "reports"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
MIN_ROWS = 60


def clean_stock(path):
    df = pd.read_csv(path, dtype={"code": "string"})
    required = ["date", "code", "open", "high", "low", "close", "volume"]
    before = len(df)
    for c in required:
        if c not in df.columns:
            raise ValueError(f"股票数据缺少字段：{c}")
    df["code"] = df["code"].str.strip().str.zfill(6)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for c in ["open", "high", "low", "close", "volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    stats = {
        "before": before,
        "invalid_date": int(df.date.isna().sum()),
        "code_invalid": int((~df.code.str.fullmatch(r"\d{6}")).sum()),
        "key_null": int(df[required].isna().any(axis=1).sum()),
        "duplicate": int(df.duplicated(["date", "code"]).sum()),
        "bad_price": int((df[["open", "high", "low", "close"]] <= 0).any(axis=1).sum()),
        "bad_ohlc": int((df.high < df.low).sum()),
        "bad_volume": int((df.volume < 0).sum()),
    }
    df = df.dropna(subset=required).drop_duplicates(["date", "code"], keep="last")
    df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
    df = df[df.high >= df.low]
    df = df[df.volume >= 0]
    counts = df.groupby("code").size()
    excluded = counts[counts < MIN_ROWS].to_dict()
    df = df[~df.code.isin(excluded)]
    df = df.sort_values(["code", "date"])
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")
    stats["after"] = len(df)
    stats["excluded_short_history"] = excluded
    return df, stats


def clean_benchmark(path):
    df = pd.read_csv(path)
    required = ["date", "close"]
    for c in required:
        if c not in df.columns:
            raise ValueError(f"基准数据缺少字段：{c}")
    before = len(df)
    df["date"] = pd.to_datetime(df.date, errors="coerce")
    for c in [x for x in ["open", "high", "low", "close", "volume"] if x in df]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    stats = {"before": before, "invalid_date": int(df.date.isna().sum()), "key_null": int(df[required].isna().any(axis=1).sum()), "duplicate": int(df.duplicated("date").sum()), "bad_price": int((df.close <= 0).sum())}
    df = df.dropna(subset=required).drop_duplicates("date", keep="last")
    df = df[df.close > 0].sort_values("date")
    df["date"] = df.date.dt.strftime("%Y-%m-%d")
    stats["after"] = len(df)
    return df, stats


def main():
    stocks, s = clean_stock(RAW_DIR / "stock_raw_30.csv")
    benchmark, b = clean_benchmark(RAW_DIR / "benchmark_raw_30.csv")
    stocks.to_csv(CLEAN_DIR / "stock_data_30.csv", index=False, encoding="utf-8-sig")
    benchmark.to_csv(CLEAN_DIR / "benchmark_30.csv", index=False, encoding="utf-8-sig")
    pool = pd.read_csv(ROOT / "data" / "stock_pool_30.csv", dtype={"code": "string"})
    counts = stocks.groupby("code").size().rename("rows").reset_index()
    pool = pool.merge(counts, on="code", how="left")
    pool.to_csv(REPORT_DIR / "stock_pool_30_with_counts.csv", index=False, encoding="utf-8-sig")
    report = f'''# 30只股票数据质量检查记录\n\n## 统一规则\n- 数据源：AkShare\n- 数据区间：2021-01-01至2026-09-30；实际交易日以接口返回为准\n- 股票池：30只固定A股，行业分散，不使用未来成分股名单\n- 股票价格：前复权（qfq）\n- 基准：沪深300指数000300\n- 60日动量筛选：少于{MIN_ROWS}条记录的股票排除\n\n## 股票数据检查\n- 清洗前行数：{s['before']:,}\n- 清洗后行数：{s['after']:,}\n- 清洗后股票数：{stocks.code.nunique()}\n- 时间范围：{stocks.date.min()}至{stocks.date.max()}\n- 无效日期：{s['invalid_date']}\n- 非6位代码：{s['code_invalid']}\n- 关键字段空值行：{s['key_null']}\n- 重复股票-日期记录：{s['duplicate']}\n- 非法价格记录：{s['bad_price']}\n- 最高价低于最低价：{s['bad_ohlc']}\n- 负成交量：{s['bad_volume']}\n- 历史记录不足60条而排除：{s['excluded_short_history']}\n\n## 基准数据检查\n- 清洗前行数：{b['before']:,}\n- 清洗后行数：{b['after']:,}\n- 时间范围：{benchmark.date.min()}至{benchmark.date.max()}\n- 无效日期：{b['invalid_date']}\n- 关键字段空值行：{b['key_null']}\n- 重复日期记录：{b['duplicate']}\n- 非法收盘价：{b['bad_price']}\n\n## 结论\n- 原始数据保存在data/raw_30，清洗数据保存在data/clean_30，未覆盖原10只版本。\n- 当前检查只说明数据质量和可用性，不证明策略一定有效。\n- 固定30只股票可能存在幸存者偏差和行业代表性不足，正式报告中应说明局限。\n- 回测必须使用信号日收盘后生成信号、下一交易日成交的规则，以避免未来数据泄露。\n'''
    (REPORT_DIR / "data_quality_check_30.md").write_text(report, encoding="utf-8")
    print(report)

if __name__ == "__main__":
    main()
