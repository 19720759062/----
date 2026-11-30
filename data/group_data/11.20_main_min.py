import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ================= 1. 配置路径（自动寻找） =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 价格数据
PRICE_FILE = os.path.join(BASE_DIR, "data", "clean_30", "stock_data_30.csv")
if not os.path.exists(PRICE_FILE):
    PRICE_FILE = os.path.join(BASE_DIR, "data", "clean_30", "stock_data_30.xlsx")

# 基准数据
BENCH_FILE = os.path.join(BASE_DIR, "data", "clean_30", "benchmark_30.csv")
if not os.path.exists(BENCH_FILE):
    BENCH_FILE = os.path.join(BASE_DIR, "data", "clean_30", "benchmark_30.xlsx")

# 信号数据（自动匹配 csv 或 xlsx）
SIGNAL_FILE = os.path.join(BASE_DIR, "signals", "signals.csv")
if not os.path.exists(SIGNAL_FILE):
    SIGNAL_FILE = os.path.join(BASE_DIR, "signals", "signals.xlsx")

INITIAL_CAPITAL = 100000
COMMISSION = 0.0003
SLIPPAGE = 0.001

# ================= 2. 究极读取函数 =================
def load_data(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"找不到文件: {path}，请检查是不是放错位置了！")
    
    # 尝试用 csv 读取
    if path.endswith('.csv'):
        try:
            return pd.read_csv(path, encoding='utf-8')
        except UnicodeDecodeError:
            try:
                return pd.read_csv(path, encoding='gbk')
            except Exception:
                # 如果用 csv 读不出来，可能是个假 csv（其实是 excel），强制用 excel 引擎读
                return pd.read_excel(path, engine='openpyxl')
    else:
        return pd.read_excel(path, engine='openpyxl')

# 自动纠错表头列名
def standardize_columns(df):
    df.columns = [str(c).strip().lower() for c in df.columns]
    col_map = {}
    for c in df.columns:
        if c in ['date', '日期', '时间', 'trade_date']: col_map[c] = 'date'
        elif c in ['code', '代码', '股票代码', 'symbol', '证券代码']: col_map[c] = 'code'
        elif c in ['open', '开盘价', '开盘']: col_map[c] = 'open'
        elif c in ['close', '收盘价', '收盘']: col_map[c] = 'close'
    df = df.rename(columns=col_map)
    return df

# ================= 3. 主回测函数 =================
def run_min_backtest():
    print("1. 正在读取数据，请稍候...")
    df_price = standardize_columns(load_data(PRICE_FILE))
    df_bench = standardize_columns(load_data(BENCH_FILE))
    df_signal = standardize_columns(load_data(SIGNAL_FILE))
    
    # 统一日期格式
    df_price['date'] = pd.to_datetime(df_price['date'])
    df_bench['date'] = pd.to_datetime(df_bench['date'])
    df_signal['date'] = pd.to_datetime(df_signal['date'])
    
    # 确保 code 是字符串格式
    df_price['code'] = df_price['code'].astype(str)
    df_signal['code'] = df_signal['code'].astype(str)

    all_dates = sorted(df_price['date'].unique())
    print(f"2. 开始跑模拟，共 {len(all_dates)} 个交易日")
    
    cash = INITIAL_CAPITAL
    holdings = {}
    daily_records = []
    
    # 把信号按日期分好组
    signals_by_date = df_signal.groupby('date')['code'].apply(list).to_dict()

    for i, today in enumerate(all_dates):
        if today in signals_by_date and i < len(all_dates) - 1:
            tomorrow = all_dates[i+1]
            targets = signals_by_date[today]
            
            # --- 卖出 ---
            for code, shares in list(holdings.items()):
                px = df_price[(df_price['date']==tomorrow) & (df_price['code']==code)]
                if not px.empty:
                    price = px.iloc[0]['open'] * (1 - SLIPPAGE)
                    cash += shares * price * (1 - COMMISSION)
                    del holdings[code]
            
            # --- 买入 ---
            if targets:
                cash_per = cash / len(targets)
                for code in targets:
                    px = df_price[(df_price['date']==tomorrow) & (df_price['code']==code)]
                    if not px.empty:
                        price = px.iloc[0]['open'] * (1 + SLIPPAGE)
                        shares = int(cash_per / price / 100) * 100
                        if shares > 0:
                            cash -= shares * price * (1 + COMMISSION)
                            holdings[code] = holdings.get(code, 0) + shares

        # --- 每日盯市 ---
        stock_val = 0
        for c, s in holdings.items():
            px = df_price[(df_price['date']==today) & (df_price['code']==c)]
            if not px.empty:
                stock_val += px.iloc[0]['close'] * s
        
        total_val = cash + stock_val
        daily_records.append({'date': today, 'strategy_nav': total_val / INITIAL_CAPITAL})

    # ================= 4. 输出结果 =================
    print("3. 正在生成结果文件和画图...")
    os.makedirs('reports', exist_ok=True)
    os.makedirs('figures', exist_ok=True)
    
    df_nav = pd.DataFrame(daily_records)
    
    # 处理基准
    df_bench = df_bench.sort_values('date')
    df_bench['benchmark_nav'] = df_bench['close'] / df_bench['close'].iloc[0]
    
    # 合并策略和基准
    df_nav = pd.merge(df_nav, df_bench[['date', 'benchmark_nav']], on='date', how='left')
    df_nav['benchmark_nav'] = df_nav['benchmark_nav'].ffill().fillna(1.0)
    df_nav = df_nav[['date', 'strategy_nav', 'benchmark_nav']]
    
    # 存 CSV
    df_nav.to_csv('reports/nav_min.csv', index=False)
    
    # 画图
    plt.figure(figsize=(10, 5))
    plt.plot(df_nav['date'], df_nav['strategy_nav'], label='Strategy', color='red')
    plt.plot(df_nav['date'], df_nav['benchmark_nav'], label='Benchmark (CSI 300)', color='blue')
    plt.title('Minimal Backtest Result')
    plt.legend()
    plt.savefig('figures/nav_min.png')
    
    print("✅ 11/20 任务完成！请去 reports/ 和 figures/ 文件夹查看。")

if __name__ == "__main__":
    run_min_backtest()