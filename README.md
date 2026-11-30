# A股多因子选股回测系统

> 量化交易课程小组作业：动量 + 均线 + 低波动三因子选股。当前数据版为30只固定A股，进行行业分散，用于课程项目的可复现回测；不代表全A股。

## 1. 数据说明

- 数据源：AkShare。
- 股票行情接口：`stock_zh_a_hist_tx`。
- 沪深300接口：`index_zh_daily_tx`，指数代码`sh000300`（000300）。
- 频率：日频。
- 请求区间：2021-01-01至2026-09-30。
- 当前实际交易区间：2021-01-04至2026-09-30。2021-01-01不是交易日，因此首条记录从2021-01-04开始。
- 股票池：30只固定股票，行业分布和选择理由见`data/stock_pool_30.csv`及`reports/stock_pool_30_industry_distribution.md`。
- 股票价格：前复权，下载参数`adjust="qfq"`。前复权便于计算历史收益率和因子；回测成交价格、滑点和交易成本仍按回测模块统一假设处理。
- 基准：沪深300指数。策略净值和基准净值应使用相同日期区间。
- 未来数据控制：不使用未来成分股名单或未来行情。策略信号在信号日收盘后计算，最早于下一交易日成交。

## 2. 数据字段

`stock_data_30.csv`包含：

| 字段 | 说明 |
|---|---|
| `date` | 交易日期，YYYY-MM-DD |
| `code` | 六位股票代码，按文本保存以保留前导零 |
| `open` | 前复权开盘价 |
| `high` | 前复权最高价 |
| `low` | 前复权最低价 |
| `close` | 前复权收盘价 |
| `volume` | 成交量 |

基准文件至少包含`date`和`close`，并保留可用的OHLC及成交量字段。

## 3. 目录与脚本

```text
data/
├─ raw_30/                 # 原始下载结果，不直接修改
├─ clean_30/               # 清洗后数据
│  ├─ stock_data_30.csv
│  └─ benchmark_30.csv
└─ stock_pool_30.csv        # 股票代码、名称、行业、选择理由

src/data/
├─ download_30.py           # 下载30只股票及沪深300
├─ clean_30.py              # 清洗、质量筛选并生成检查记录
├─ data_loader.py           # 项目主读取入口，读取30只版本
└─ data_loader_30.py        # 30只版本专用读取入口

reports/
├─ data_quality_check_30.md
├─ stock_pool_30_description.md
├─ stock_pool_30_industry_distribution.md
└─ stock_pool_30_limitations.md
```

## 4. 环境安装

建议使用Python 3.10或以上版本。在项目根目录运行：

```bash
python -m pip install -r requirements.txt
```

当前requirements至少需要AkShare和pandas。AkShare接口可能更新；若重新下载失败，应记录错误并测试接口，不要静默替换数据源。

## 5. 数据下载、清洗与读取

重新从AkShare下载数据（需要网络，接口可能限流）：

```bash
python src/data/download_30.py
```

清洗原始数据并生成质量检查记录：

```bash
python src/data/clean_30.py
```

读取并检查30只股票数据：

```bash
python src/data/data_loader.py
```

也可调用专用读取程序：

```bash
python src/data/data_loader_30.py
```

读取接口提供`load_stock_data()`、`load_benchmark_data()`、`get_stock_list()`和`check_data_range()`函数。代码列按字符串读取，避免股票代码前导零丢失。

## 6. 缺失值、异常值和排除规则

- 日期无法解析的行作为无效日期记录并在质量报告中计数。
- 关键字段（date、code、open、high、low、close、volume）为空的行排除。
- 同一股票同一交易日的重复记录去重；保留最后一条并记录重复数量。
- 任一OHLC价格小于等于0的记录排除。
- 最高价低于最低价的记录排除。
- 成交量为负的记录排除。
- 股票历史行情少于60条时排除，因为策略需要60日动量；本次30只均达到最低历史长度，没有因该规则排除股票。
- 原始文件保留在`data/raw_30/`，清洗结果另存`data/clean_30/`，不覆盖原始数据。
- 清洗前后行数、各异常数和日期范围写入`reports/data_quality_check_30.md`。

## 7. 当前数据质量摘要

根据当前交付数据：30只股票共41,761行，沪深300基准1,393行；股票与基准的实际区间均为2021-01-04至2026-09-30。当前检查结果：无效日期0、非6位代码0、关键字段空值0、重复股票-日期记录0、非法价格0、最高价低于最低价0、负成交量0；少于60条记录并排除的股票为0只。详细结果以`reports/data_quality_check_30.md`为准。

## 8. 股票池局限性

- 30只固定股票不是全A股，行业分散也不等同于严格行业中性。
- 固定股票池可能存在幸存者偏差，尤其是未完整纳入历史退市股票和各历史时点可交易股票。
- 这些数据主要用于课程项目的可复现回测闭环，不应据此声称策略对全市场有效。
- 数据质量检查通过只说明数据基础可用，不代表策略有效或必然盈利。
- 局限详见`reports/stock_pool_30_limitations.md`。

## 9. 当前数据版本的复现

本仓库保留已下载的原始数据和清洗数据。为保证报告和回测数值一致，正式分析应使用当前固定数据文件；重新下载可能因数据源修订而产生差异。复现时应记录下载日期、依赖版本、数据文件版本和运行结果。

## 10. AI辅助说明

AI可以协助代码框架和文档整理。项目成员负责确认数据规则、审核股票池、运行测试、检查质量结果、判断数据局限，并对最终提交负责。AI生成的代码不等于未经审核的正确结果。

## 11. 数据负责人交付文件

- `data/clean_30/stock_data_30.csv`
- `data/clean_30/benchmark_30.csv`
- `data/stock_pool_30.csv`
- `src/data/download_30.py`
- `src/data/clean_30.py`
- `src/data/data_loader.py`
- `reports/data_quality_check_30.md`
- `reports/stock_pool_30_description.md`
- `reports/stock_pool_30_industry_distribution.md`
- `reports/stock_pool_30_limitations.md`
