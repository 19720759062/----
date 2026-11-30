from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "data" / "clean_30"

def load_stock_data(path=None):
    """读取30只固定股票的清洗数据，code强制为字符串以保留前导零。"""
    return pd.read_csv(path or CLEAN_DIR / "stock_data_30.csv", dtype={"code": "string"}, parse_dates=["date"])

def load_benchmark_data(path=None):
    """读取沪深300清洗数据。"""
    return pd.read_csv(path or CLEAN_DIR / "benchmark_30.csv", parse_dates=["date"])

def get_stock_list(path=None):
    return sorted(load_stock_data(path)["code"].dropna().unique().tolist())

def check_data_range():
    stocks, benchmark = load_stock_data(), load_benchmark_data()
    return {
        "stock_count": int(stocks["code"].nunique()),
        "stock_rows": len(stocks),
        "stock_start": stocks["date"].min().strftime("%Y-%m-%d"),
        "stock_end": stocks["date"].max().strftime("%Y-%m-%d"),
        "benchmark_rows": len(benchmark),
        "benchmark_start": benchmark["date"].min().strftime("%Y-%m-%d"),
        "benchmark_end": benchmark["date"].max().strftime("%Y-%m-%d"),
    }

if __name__ == "__main__":
    print(check_data_range())
    print("股票代码样例：", get_stock_list()[:10])
    print(load_stock_data().head(3).to_string(index=False))
