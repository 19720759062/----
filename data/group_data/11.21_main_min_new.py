import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ================= 1. 配置路径 =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PRICE_FILE = os.path.join(BASE_DIR, "data", "clean_30", "stock_data_30.csv")
if not os.path.exists(PRICE_FILE):
    PRICE_FILE = os.path.join(BASE_DIR, "data", "clean_30", "stock_data_30.xlsx")

BENCH_FILE = os.path.join(BASE_DIR, "data", "clean_30", "benchmark_30.csv")
if not os.path.exists(BENCH_FILE):
    BENCH_FILE = os.path.join(BASE_DIR, "data", "clean_30", "benchmark_30.xlsx")

SIGNAL_FILE = os.path.join(BASE_DIR, "signals", "signals.csv")
if not os.path.exists(SIGNAL_FILE):
    SIGNAL_FILE = os.path.join(BASE_DIR, "signals", "signals.xlsx")

INITIAL_CAPITAL = 100000
COMMISSION = 0.0003
STAMP_TAX = 0.0005
SLIPPAGE = 0.001

def load_data(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"找不到文件: {path}")
    if path.endswith('.csv'):
        try:
            return pd.read_csv(path, encoding='utf-8')
        except UnicodeDecodeError:
            try:
                return pd.read_csv(path, encoding='gbk')
            except Exception:
                return pd.read_excel(path, engine='openpyxl')
    else:
        return pd.read_excel(path, engine='openpyxl')

def standardize_columns(df):
    df.columns = [str(c).strip().lower() for c in df.columns]
    col_map = {}
    for c in df.columns:
        if c in ['date', '日期', '时间', 'trade_date']: col_map[c] = 'date'
        elif c in ['code', '代码', '股票代码', 'symbol', '证券代码']: col_map[c] = 'code'
        elif c in ['open', '开盘价', '开盘']: col_map[c] = 'open'
        elif c in ['close', '收盘价', '收盘']: col_map[c] = 'close'
    return df.rename(columns=col_map)

# ================= 2. 主回测函数 =================
def run_backtest():
    print("1. 正在读取数据...")
    df_price = standardize_columns(load_data(PRICE_FILE))
    df_bench = standardize_columns(load_data(BENCH_FILE))
    df_signal = standardize_columns(load_data(SIGNAL_FILE))
    
    df_price['date'] = pd.to_datetime(df_price['date'])
    df_bench['date'] = pd.to_datetime(df_bench['date'])
    df_signal['date'] = pd.to_datetime(df_signal['date'])
    
    df_price['code'] = df_price['code'].astype(str)
    df_signal['code'] = df_signal['code'].astype(str)

    all_dates = sorted(df_price['date'].unique())
    print(f"2. 开始回测，共 {len(all_dates)} 个交易日...")
    
    cash = INITIAL_CAPITAL
    holdings = {}
    trades = []       # 新增：用来记录交易明细
    daily_nav = []    # 记录每日净值
    
    signals_by_date = df_signal.groupby('date')['code'].apply(list).to_dict()

    for i, today in enumerate(all_dates):
        if today in signals_by_date and i < len(all_dates) - 1:
            tomorrow = all_dates[i+1]
            targets = signals_by_date[today]
            
            # --- 1. 卖出逻辑 ---
            for code, shares in list(holdings.items()):
                if code not in targets and holdings[code] > 0:
                    px = df_price[(df_price['date']==tomorrow) & (df_price['code']==code)]
                    if not px.empty:
                        sell_price = px.iloc[0]['open'] * (1 - SLIPPAGE)
                        amount = sell_price * shares
                        cost = amount * (COMMISSION + STAMP_TAX) # 卖出扣印花税
                        
                        cash += (amount - cost)
                        trades.append({
                            'date': tomorrow, 'code': code, 'direction': 'sell', 
                            'price': round(sell_price, 2), 'shares': shares, 
                            'amount': round(amount, 2), 'cost': round(cost, 2)
                        })
                        del holdings[code]
            
            # --- 2. 买入逻辑 ---
            if targets:
                # 先算一下当前总资产用来等权分配
                current_stock_val = sum([df_price[(df_price['date']==tomorrow) & (df_price['code']==c)].iloc[0]['open'] * s 
                                         for c, s in holdings.items() 
                                         if not df_price[(df_price['date']==tomorrow) & (df_price['code']==c)].empty])
                total_asset = cash + current_stock_val
                cash_per_stock = total_asset / len(targets)
                
                for code in targets:
                    px = df_price[(df_price['date']==tomorrow) & (df_price['code']==code)]
                    if not px.empty:
                        buy_price = px.iloc[0]['open'] * (1 + SLIPPAGE)
                        # 100股取整
                        shares_to_buy = int(cash_per_stock / buy_price / 100) * 100
                        
                        if shares_to_buy > 0:
                            amount = buy_price * shares_to_buy
                            cost = amount * COMMISSION # 买入只有佣金
                            if cash >= (amount + cost):
                                cash -= (amount + cost)
                                holdings[code] = holdings.get(code, 0) + shares_to_buy
                                trades.append({
                                    'date': tomorrow, 'code': code, 'direction': 'buy', 
                                    'price': round(buy_price, 2), 'shares': shares_to_buy, 
                                    'amount': round(amount, 2), 'cost': round(cost, 2)
                                })

        # --- 3. 每日盯市 ---
        stock_val = 0
        for c, s in holdings.items():
            px = df_price[(df_price['date']==today) & (df_price['code']==c)]
            if not px.empty:
                stock_val += px.iloc[0]['close'] * s
        
        total_val = cash + stock_val
        daily_nav.append({'date': today, 'strategy_nav': total_val / INITIAL_CAPITAL})

    # ================= 3. 输出结果 =================
    print("3. 正在生成结果文件和画图...")
    os.makedirs('reports', exist_ok=True)
    os.makedirs('figures', exist_ok=True)
    
    # 3.1 保存交易记录
    df_trades = pd.DataFrame(trades)
    df_trades.to_csv('reports/trades.csv', index=False)
    
    # 3.2 保存每日净值
    df_nav = pd.DataFrame(daily_nav)
    df_bench = df_bench.sort_values('date')
    df_bench['benchmark_nav'] = df_bench['close'] / df_bench['close'].iloc[0]
    
    df_nav = pd.merge(df_nav, df_bench[['date', 'benchmark_nav']], on='date', how='left')
    df_nav['benchmark_nav'] = df_nav['benchmark_nav'].ffill().fillna(1.0)
    df_nav = df_nav[['date', 'strategy_nav', 'benchmark_nav']]
    df_nav.to_csv('reports/daily_nav.csv', index=False)
    
    # 3.3 画图
    plt.figure(figsize=(10, 5))
    plt.plot(df_nav['date'], df_nav['strategy_nav'], label='Strategy', color='red')
    plt.plot(df_nav['date'], df_nav['benchmark_nav'], label='Benchmark (CSI 300)', color='blue')
    plt.title('Backtest Result')
    plt.legend()
    plt.savefig('figures/nav_min.png')
    
    print("✅ 11/21 任务完成！生成了 reports/trades.csv 和 reports/daily_nav.csv")

if __name__ == "__main__":
    run_backtest()