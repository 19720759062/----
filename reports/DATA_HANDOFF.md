# 数据负责人交付说明

## 已完成

- 统一数据区间：2021-01-01 至 2026-09-30；实际交易日从2021-01-04开始。
- 数据源：AkShare。
- 股票池：10只固定A股，见 `src/data/download.py`。
- 价格类型：前复权。
- 基准：沪深300指数 `000300`。
- 股票原始数据：13,930行，10只股票。
- 基准原始数据：1,393行。
- 缺失值、重复值、非法价格、异常OHLC和负成交量检查均通过。

## 组员测试方式

在项目根目录运行：

```bash
python -m pip install -r requirements.txt
python src/data/data_loader.py
```

如需重新下载：

```bash
python src/data/download.py
python src/data/clean.py
```

## 输出文件

- `data/clean/stock_data.csv`
- `data/clean/benchmark.csv`
- `src/data/download.py`
- `src/data/clean.py`
- `src/data/data_loader.py`
- `reports/data_field_description.md`
- `reports/data_quality_check.md`
- `requirements.txt`

## 注意事项

- 原始数据保存在 `data/raw/`，清洗程序不会覆盖原始数据。
- `code`字段必须按文本读取，以保留股票代码前导零。

## 30只股票扩展版本

为提高行业分散度，在保留原10只版本的基础上新增30只固定股票版本。

运行方式：

```bash
python src/data/download_30.py
python src/data/clean_30.py
python src/data/data_loader_30.py
```

输出文件：

- `data/clean_30/stock_data_30.csv`
- `data/clean_30/benchmark_30.csv`
- `data/stock_pool_30.csv`
- `reports/stock_pool_30_description.md`
- `reports/stock_pool_30_industry_distribution.md`
- `reports/stock_pool_30_limitations.md`
- `reports/data_quality_check_30.md`

30只版本当前结果：股票30只、股票数据41,761行、沪深300基准1,393行；股票与基准实际时间范围均为2021-01-04至2026-09-30。当前版本用于课程项目的可复现回测，不代表全A股，固定股票池可能存在幸存者偏差。

