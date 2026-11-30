from pathlib import Path
import time
import akshare as ak
import pandas as pd

START_DATE = "20210101"
END_DATE = "20260930"
ADJUST = "qfq"
STOCK_POOL = {
    "000001": ("平安银行", "银行金融", "大型商业银行，补充金融行业代表"),
    "600036": ("招商银行", "银行金融", "零售银行代表，降低单一银行依赖"),
    "601318": ("中国平安", "保险金融", "保险与综合金融代表"),
    "600030": ("中信证券", "证券金融", "证券行业代表"),
    "600519": ("贵州茅台", "食品饮料", "高端消费代表"),
    "000858": ("五粮液", "食品饮料", "白酒行业第二个代表，检验行业内部稳定性"),
    "600887": ("伊利股份", "食品饮料", "大众消费和乳业代表"),
    "000333": ("美的集团", "家电制造", "家电龙头和制造业代表"),
    "000651": ("格力电器", "家电制造", "家电行业另一代表"),
    "600690": ("海尔智家", "家电制造", "白色家电和全球化制造代表"),
    "600276": ("恒瑞医药", "医药", "创新药代表"),
    "603259": ("药明康德", "医药", "医药研发服务代表"),
    "000538": ("云南白药", "医药", "中药和消费医疗代表"),
    "000063": ("中兴通讯", "通信科技", "通信设备代表"),
    "600588": ("用友网络", "软件科技", "企业软件代表"),
    "002415": ("海康威视", "电子科技", "安防和电子科技代表"),
    "300750": ("宁德时代", "新能源制造", "动力电池代表"),
    "601012": ("隆基绿能", "新能源制造", "光伏制造代表"),
    "002594": ("比亚迪", "汽车制造", "新能源汽车和制造代表"),
    "600104": ("上汽集团", "汽车制造", "传统汽车制造代表"),
    "600028": ("中国石化", "能源", "石化能源代表"),
    "601857": ("中国石油", "能源", "油气能源代表"),
    "600900": ("长江电力", "公用事业", "水电公用事业代表"),
    "601006": ("大秦铁路", "交通运输", "铁路运输代表"),
    "600009": ("上海机场", "交通运输", "机场交通代表"),
    "601668": ("中国建筑", "建筑材料", "建筑行业代表"),
    "600585": ("海螺水泥", "建筑材料", "水泥建材代表"),
    "601899": ("紫金矿业", "有色金属", "有色金属资源代表"),
    "600309": ("万华化学", "化工制造", "化工制造代表"),
    "601398": ("工商银行", "银行金融", "大型银行代表，补充金融样本"),
}
ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw_30"
RAW_DIR.mkdir(parents=True, exist_ok=True)


def stock_symbol(code):
    return ("sh" if code.startswith("6") else "sz") + code


def normalize_stock(df, code):
    required = ["date", "open", "high", "low", "close", "volume"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{code}缺少字段{missing}，实际字段为{list(df.columns)}")
    out = df[required].copy()
    out.insert(1, "code", code)
    out["date"] = pd.to_datetime(out["date"], errors="raise").dt.strftime("%Y-%m-%d")
    return out


def normalize_benchmark(df):
    required = ["date", "open", "high", "low", "close", "volume"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"基准缺少字段{missing}，实际字段为{list(df.columns)}")
    out = df[required].copy()
    out["date"] = pd.to_datetime(out["date"], errors="raise").dt.strftime("%Y-%m-%d")
    return out


def download_one(code):
    return ak.stock_zh_a_hist_tx(symbol=stock_symbol(code), start_date=START_DATE, end_date=END_DATE, adjust=ADJUST)


def main():
    test_code = next(iter(STOCK_POOL))
    test = normalize_stock(download_one(test_code), test_code)
    test.to_csv(RAW_DIR / "test_stock_" + test_code + ".csv" if False else RAW_DIR / f"test_stock_{test_code}.csv", index=False, encoding="utf-8-sig")
    print(f"单只测试通过：{test_code}，{len(test)}行，字段={list(test.columns)}")
    frames = []
    for i, (code, (name, sector, reason)) in enumerate(STOCK_POOL.items(), 1):
        print(f"[{i}/{len(STOCK_POOL)}] 下载 {code} {name} | {sector}")
        df = test if code == test_code else normalize_stock(download_one(code), code)
        if df.empty:
            raise RuntimeError(f"{code}没有返回数据")
        frames.append(df)
        time.sleep(0.5)
    stocks = pd.concat(frames, ignore_index=True)
    stocks.to_csv(RAW_DIR / "stock_raw_30.csv", index=False, encoding="utf-8-sig")
    benchmark = normalize_benchmark(ak.index_zh_daily_tx(symbol="sh000300", start_date=START_DATE, end_date=END_DATE))
    benchmark.to_csv(RAW_DIR / "benchmark_raw_30.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([{"code": c, "name": v[0], "sector": v[1], "selection_reason": v[2]} for c, v in STOCK_POOL.items()]).to_csv(ROOT / "data" / "stock_pool_30.csv", index=False, encoding="utf-8-sig")
    print(f"股票原始数据：{len(stocks):,}行，{stocks['code'].nunique()}只")
    print(f"基准原始数据：{len(benchmark):,}行")

if __name__ == "__main__":
    main()
