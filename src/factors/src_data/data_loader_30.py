from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT / "data" / "clean_30"

def load_stock_data(path=None):
    return pd.read_csv(path or CLEAN_DIR / "stock_data_30.csv", dtype={"code": "string"}, parse_dates=["date"])

def load_benchmark_data(path=None):
    return pd.read_csv(path or CLEAN_DIR / "benchmark_30.csv", parse_dates=["date"])

def check_data_range():
    s, b = load_stock_data(), load_benchmark_data()
    return {"stock_count": int(s.code.nunique()), "stock_rows": len(s), "stock_start": str(s.date.min().date()), "stock_end": str(s.date.max().date()), "benchmark_rows": len(b), "benchmark_start": str(b.date.min().date()), "benchmark_end": str(b.date.max().date())}

if __name__ == "__main__":
    print(check_data_range())
    print(load_stock_data().head(3).to_string(index=False))
